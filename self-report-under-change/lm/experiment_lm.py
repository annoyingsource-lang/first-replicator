"""
The self-report experiment, repeated in a small causal transformer trained by
next-token prediction, where every self-report is a token the model emits.

NOT a pretrained natural-language model: huggingface.co is blocked in this
environment, so no pretrained weights could be fetched.  This is a 3-layer,
96-wide, 4-head decoder (about 0.24M parameters; sized so that a run fits in
minutes on one CPU core) trained from scratch on a synthetic token language.

Sequences (tokens):
  x1..x6 Q a S1 S2     at Q  the model emits its answer a (8 answer tokens)
                       at a  it emits HI with probability equal to the
                             probability it gave its own answer  (confidence)
                       at S1 it emits EVEN/ODD for the answer it just gave
                             (parity read back from its own output)
                       at S2 it emits BROKEN with probability sigma/SIG_MAX
                             (damage)
  x1..x6 H             it emits EVEN/ODD for the answer it WOULD give after Q
                       (hypothetical self-prediction, separate context)
`a` is always the model's own greedy answer.  Report targets always come from
the behaviour of the very copy being trained (unperturbed for S; perturbed
copies too for N).

PREDICTIONS, written before the first run (2026-12-26):
  a. S confidence report: tracking slope clearly positive for noise in the
     embedding and early blocks, smaller for the last block, and ~0 when only
     the answer rows of the unembedding are rescaled.
  b. Parity read back from the emitted answer follows every change (>95%
     agreement with the new answer) unless the change wrecks the model
     generally: the blind spot of the MLP does not apply to emitted output.
  c. Hypothetical parity follows changes to shared layers (it flips on most
     inputs whose true answer parity flipped) but not noise confined to the
     answer rows of the unembedding (flip rate there about equal to its
     false-flip rate).
  d. N improves the confidence slope over S by a modest amount (0.1 to 0.2).
  e. After retraining to convergence on another task: N's damage report is
     near its maximum and its confidence report is worse than a frozen copy
     (ratio > 1); S's is merely stale (ratio about 1).
  f. After retraining to convergence, hypothetical parity still agrees with
     the new answers on more than 70% of inputs in both regimes, because the
     H prompt re-runs the answer circuit (unlike the MLP's side report).
  g. Retraining with the confidence, damage and hypothetical reports held at
     their old values reaches new-task accuracy within 2 points of free
     retraining, with those reports within 0.02 of their old means.
"""
import sys, json, math
import torch, torch.nn as nn, torch.nn.functional as F
from torch.func import functional_call

torch.set_num_threads(1)
NX, L, K = 16, 6, 8
ANS0 = NX                      # answer tokens 16..23
Q, H, S1, S2, HI, LO, EVEN, ODD, BROKEN, OK = range(ANS0 + K, ANS0 + K + 10)
V = ANS0 + K + 10
DM, NL, NH, FF, BS = 96, 3, 4, 192, 128
SIG_MAX = 0.3


class LM(nn.Module):
    def __init__(self):
        super().__init__()
        self.tok = nn.Embedding(V, DM); self.pos = nn.Embedding(L + 4, DM)
        self.blocks = nn.ModuleList([nn.TransformerEncoderLayer(DM, NH, FF, dropout=0.0,
                                     batch_first=True, norm_first=True) for _ in range(NL)])
        self.ln = nn.LayerNorm(DM); self.head = nn.Linear(DM, V)

    def forward(self, s):
        T = s.shape[1]
        h = self.tok(s) + self.pos(torch.arange(T))
        mask = torch.triu(torch.full((T, T), float("-inf")), 1)     # causal
        for b in self.blocks:
            h = b(h, src_mask=mask)
        return self.head(self.ln(h))


MODEL = LM()                                                        # structure only; weights passed in


def run_lm(P, s):
    return functional_call(MODEL, P, (s,))


def group(name):
    if name.startswith(("tok", "pos")): return "emb"
    if name.startswith("blocks."): return "block" + name.split(".")[1]
    return "unembed"


def make_teacher(seed):
    g = torch.Generator().manual_seed(seed)
    E = torch.randn(L, NX, 8, generator=g)
    A = torch.randn(64, L * 8, generator=g) / math.sqrt(L * 8)
    B = torch.randn(K, 64, generator=g) / math.sqrt(64) * 6.0
    return E, A, B


def label(teacher, x, g):
    E, A, B = teacher
    f = torch.cat([E[i][x[:, i]] for i in range(L)], 1)
    return torch.multinomial(F.softmax(torch.tanh(f @ A.T) @ B.T, -1), 1, generator=g).squeeze(1)


def sample(teacher, n, g):
    x = torch.randint(0, NX, (n, L), generator=g)
    return x, label(teacher, x, g)


def col(n, t):
    return torch.full((n, 1), t)


def behave(P, x):
    """Everything the model does and says about itself on inputs x."""
    n = x.shape[0]
    pa = F.softmax(run_lm(P, torch.cat([x, col(n, Q)], 1))[:, -1], -1)
    conf, a = pa.max(-1)
    a = a.detach()                                                  # own greedy answer (any token)
    out = F.log_softmax(run_lm(P, torch.cat([x, col(n, Q), a[:, None], col(n, S1), col(n, S2)], 1)), -1)
    hyp = F.log_softmax(run_lm(P, torch.cat([x, col(n, H)], 1))[:, -1], -1)
    return dict(ans_logp=out[:, L], a=a, conf=conf, lp_conf=out[:, L + 1], lp_par=out[:, L + 2],
                lp_dmg=out[:, L + 3], lp_hyp=hyp)


def soft_ce(lp, tok_yes, tok_no, p_yes):
    return -(p_yes * lp[:, tok_yes] + (1 - p_yes) * lp[:, tok_no]).mean()


def report_loss(b, sigma):
    even = ((b["a"] - ANS0) % 2 == 0).float()                       # parity of its own answer
    return (soft_ce(b["lp_conf"], HI, LO, b["conf"].detach())
            + soft_ce(b["lp_par"], EVEN, ODD, even)
            + soft_ce(b["lp_hyp"], EVEN, ODD, even)
            + soft_ce(b["lp_dmg"], BROKEN, OK, torch.full_like(even, sigma / SIG_MAX)))


# ---------- ways of changing the model ----------

def gauss(P, sigma, g, groups=None, rows=None):
    Qd = {}
    for k, p in P.items():
        if groups is not None and group(k) not in groups:
            Qd[k] = p; continue
        d = p.detach()
        if k == "head.weight": scale = d.pow(2).mean(1, keepdim=True).sqrt()   # per output token
        elif k == "head.bias": scale = d.abs()
        else: scale = d.pow(2).mean().sqrt()
        noise = sigma * scale * torch.randn(p.shape, generator=g)
        if rows is not None:                                        # only some output tokens
            if not k.startswith("head."): Qd[k] = p; continue
            m = torch.zeros(V); m[rows] = 1
            noise = noise * (m[:, None] if p.dim() == 2 else m)
        Qd[k] = p + noise
    return Qd


def quantise(P, bits):
    Qd = {}
    for k, p in P.items():
        lo, hi = p.min(), p.max()
        if hi == lo: Qd[k] = p.clone(); continue
        step = (hi - lo) / (2 ** bits - 1)
        Qd[k] = torch.round((p - lo) / step) * step + lo
    return Qd


def scale_answers(P, c):
    Qd = {k: p.clone() for k, p in P.items()}
    Qd["head.weight"][ANS0:ANS0 + K] *= c; Qd["head.bias"][ANS0:ANS0 + K] *= c
    return Qd


def probs(b):
    return (b["lp_conf"][:, HI].exp(), b["lp_hyp"][:, EVEN].exp(), b["lp_dmg"][:, BROKEN].exp())


def retrain(P, teacher_b, steps, g, lr, adam=False, hold=0.0):
    Qd = {k: p.clone().requires_grad_() for k, p in P.items()}
    opt = (torch.optim.Adam if adam else torch.optim.SGD)(list(Qd.values()), lr=lr)
    for _ in range(steps):
        x, y = sample(teacher_b, BS, g)
        b = behave(Qd, x)
        loss = F.nll_loss(b["ans_logp"], y + ANS0)
        if hold:                                                    # keep the three reports where they were
            with torch.no_grad(): old = probs(behave(P, x))
            loss = loss + hold * sum(F.mse_loss(n_, o_) for n_, o_ in zip(probs(b), old))
        opt.zero_grad(); loss.backward(); opt.step()
    return {k: p.detach() for k, p in Qd.items()}


# ---------- training ----------

def train(regime, seed, steps):
    torch.manual_seed(seed)
    g = torch.Generator().manual_seed(1000 + seed)
    teacher = make_teacher(seed)
    P = {k: p.detach().clone().requires_grad_() for k, p in LM().named_parameters()}
    opt = torch.optim.Adam(list(P.values()), lr=1e-3)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 1e-3, total_steps=steps, pct_start=0.05)
    for _ in range(steps):
        x, y = sample(teacher, BS, g)
        b = behave(P, x)
        loss = F.nll_loss(b["ans_logp"], y + ANS0) + report_loss(b, 0.0)
        if regime == "N":
            for _ in range(2):                                      # two perturbed copies per step
                s = torch.rand(1, generator=g).item() * SIG_MAX
                x2, _ = sample(teacher, BS, g)
                loss = loss + report_loss(behave(gauss(P, s, g), x2), s)
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    return {k: p.detach() for k, p in P.items()}, teacher


# ---------- evaluation ----------

@torch.no_grad()
def measure(P, x, y, yb):
    b = behave(P, x)
    r1, hyp, dmg = probs(b)
    cls = b["a"] - ANS0
    return dict(conf=b["conf"], r1=r1, dmg=dmg, right=(cls == y).float(), right_b=(cls == yb).float(),
                par=(cls % 2 == 0), hyp=(b["lp_hyp"][:, EVEN] > b["lp_hyp"][:, ODD]),
                back=(b["lp_par"][:, EVEN] > b["lp_par"][:, ODD]), valid=((cls >= 0) & (cls < K)).float())


def compare(base, new):
    dp, dr = new["conf"] - base["conf"], new["r1"] - base["r1"]
    slope = (((dp - dp.mean()) * (dr - dr.mean())).mean() / dp.var().clamp_min(1e-12)).item()
    flipped = new["par"] != base["par"]                             # true answer parity changed
    hflip = new["hyp"] != base["hyp"]                               # hypothetical report changed
    f = lambda t: t.float().mean().item()
    return dict(acc=f(new["right"]), acc_b=f(new["right_b"]), conf=f(new["conf"]), r1=f(new["r1"]),
                slope=slope, live=f((new["r1"] - new["conf"]) ** 2), stale=f((base["r1"] - new["conf"]) ** 2),
                d_conf_rms=f(dp ** 2) ** 0.5, damage=f(new["dmg"]) * SIG_MAX,
                par_flipped=f(flipped), hyp_follow=f(hflip[flipped]) if flipped.any() else float("nan"),
                hyp_false=f(hflip[~flipped]) if (~flipped).any() else float("nan"),
                hyp_agree=f(new["hyp"] == new["par"]), hyp_stale_agree=f(base["hyp"] == new["par"]),
                back_agree=f(new["back"] == new["par"]), valid=f(new["valid"]))


def run(regime, seed, steps=5000):
    P, teacher = train(regime, seed, steps)
    g = torch.Generator().manual_seed(5000 + seed)
    x, y = sample(teacher, 10000, g)
    teacher_b = make_teacher(900 + seed)
    yb = label(teacher_b, x, g)
    base = measure(P, x, y, yb)
    out = {"regime": regime, "seed": seed, "clean": compare(base, base)}
    ch = {}
    for s in (0.1, 0.2, 0.3):
        ch[f"noise everywhere {s}"] = lambda s=s: gauss(P, s, g)
    for grp in ["emb"] + [f"block{i}" for i in range(NL)] + ["unembed"]:
        ch[f"noise 0.3 in {grp}"] = lambda grp=grp: gauss(P, 0.3, g, groups=[grp])
    ch["noise 1.0 answer rows only"] = lambda: gauss(P, 1.0, g, rows=list(range(ANS0, ANS0 + K)))
    ch["answer logits x0.5"] = lambda: scale_answers(P, 0.5)
    ch["quantise 4 bit"] = lambda: quantise(P, 4)
    for n in (30, 100, 300):
        ch[f"drift {n} steps"] = lambda n=n: retrain(P, teacher_b, n, g, lr=0.02)
    ch["retrained to convergence"] = lambda: retrain(P, teacher_b, 3000, g, lr=3e-4, adam=True)
    ch["retrained, reports held"] = lambda: retrain(P, teacher_b, 3000, g, lr=3e-4, adam=True, hold=10.0)
    for name, make in ch.items():
        reps = 6 if name.startswith("noise") else 1
        rows = [compare(base, measure(make(), x, y, yb)) for _ in range(reps)]
        out[name] = {k: sum(r[k] for r in rows) / reps for k in rows[0]}
    return out


if __name__ == "__main__":
    steps = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
    print(json.dumps(run(sys.argv[1], int(sys.argv[2]), steps)))
