"""Train a small sequence model on one process, in one direction, and record
its excess loss (KL divergence from the exact Bayes predictor, bits/symbol)
at fixed checkpoints.

usage: python3 train.py ARCH PROCESS_ID [PROCESS_ID ...]
       ARCH = tf (2-layer causal transformer) or gru (1-layer GRU)
Writes results/ARCH_ID.json.  3 seeds x 2 directions per process.
Environment overrides: AOT_SEEDS, AOT_STEPS, AOT_OUT, AOT_EVALSEED.
"""
import json, os, sys
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F
import processes as P

torch.set_num_threads(1)
L = 48                      # sequence length
BATCH = 32
STEPS = 2000
CHECK = [100, 200, 400, 800, 1400, 2000]
SEEDS = [0, 1, 2]
# overrides for the follow-up runs (see README): e.g. AOT_SEEDS=3,4,5 AOT_STEPS=8000
if os.environ.get("AOT_SEEDS"):
    SEEDS = [int(v) for v in os.environ["AOT_SEEDS"].split(",")]
if os.environ.get("AOT_STEPS"):
    STEPS = int(os.environ["AOT_STEPS"])
    CHECK = [100, 200, 400, 800, 1400, 2000, 3000, 4000, 6000, 8000]
    CHECK = [c for c in CHECK if c <= STEPS]
OUT = os.environ.get("AOT_OUT", "results")
EVALSEED = int(os.environ.get("AOT_EVALSEED", "99"))
N_EVAL = 512
D = 48


class TF(nn.Module):
    def __init__(self, k):
        super().__init__()
        self.emb = nn.Embedding(k + 1, D)          # symbol k = start token
        self.pos = nn.Embedding(L, D)
        layer = nn.TransformerEncoderLayer(D, 4, 4 * D, dropout=0.0,
                                           batch_first=True, norm_first=True)
        self.enc = nn.TransformerEncoder(layer, 2, enable_nested_tensor=False)
        self.ln = nn.LayerNorm(D)
        self.out = nn.Linear(D, k)
        self.register_buffer("mask", torch.triu(torch.ones(L, L, dtype=torch.bool), 1))

    def forward(self, x):
        h = self.emb(x) + self.pos(torch.arange(x.shape[1]))
        return self.out(self.ln(self.enc(h, mask=self.mask)))


class GRU(nn.Module):
    def __init__(self, k):
        super().__init__()
        self.emb = nn.Embedding(k + 1, D)
        self.rnn = nn.GRU(D, D, batch_first=True)
        self.out = nn.Linear(D, k)

    def forward(self, x):
        return self.out(self.rnn(self.emb(x))[0])


def run(arch, T, direction, seed):
    k = T.shape[0]
    rng = np.random.default_rng(1000 + seed)
    torch.manual_seed(seed)
    model = (TF if arch == "tf" else GRU)(k)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.0)
    flip = (lambda s: s[:, ::-1].copy()) if direction == "bwd" else (lambda s: s)
    G = P.reverse(T) if direction == "bwd" else T      # generator of the data as read
    # fixed evaluation set: the same sequences for both directions (reversed)
    ev = flip(P.sample(T, np.random.default_rng(EVALSEED), N_EVAL, L))
    bayes = torch.tensor(P.bayes_predictions(G, ev))
    evx = torch.tensor(ev)
    start = torch.full((1, 1), k)

    def inputs(x):                                      # shift right, start token
        return torch.cat([start.expand(x.shape[0], 1), x[:, :-1]], 1)

    res = {}
    for step in range(1, STEPS + 1):
        x = torch.tensor(flip(P.sample(T, rng, BATCH, L)))
        lr = 1e-3 * min(1.0, step / 100)
        for g in opt.param_groups:
            g["lr"] = lr
        loss = F.cross_entropy(model(inputs(x)).reshape(-1, k), x.reshape(-1))
        opt.zero_grad(); loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        if step in CHECK:
            with torch.no_grad():
                logq = F.log_softmax(model(inputs(evx)).double(), -1)
                kl = (bayes * (torch.log(bayes.clamp_min(1e-300)) - logq)).sum(-1)
                # optimal loss itself, as a check of forward/backward symmetry
                opt_loss = -(torch.log(bayes.gather(-1, evx[..., None]))).mean()
            res[step] = {"kl_bits": float(kl.mean() / np.log(2)),
                         "kl_bits_last16": float(kl[:, -16:].mean() / np.log(2)),
                         "bayes_loss_bits": float(opt_loss / np.log(2))}
    return res


if __name__ == "__main__":
    arch = sys.argv[1]
    pool = json.load(open(os.path.join(os.path.dirname(__file__) or ".", "pool.json")))
    os.makedirs(OUT, exist_ok=True)
    for pid in map(int, sys.argv[2:]):
        path = "%s/%s_%d.json" % (OUT, arch, pid)
        if os.path.exists(path):
            continue
        T = P.load(pool[pid]["T"])
        out = {"id": pid, "arch": arch, "runs": []}
        for seed in SEEDS:
            for d in ("fwd", "bwd"):
                out["runs"].append({"seed": seed, "dir": d, "res": run(arch, T, d, seed)})
        json.dump(out, open(path, "w"))
        print(path, flush=True)
