"""
Does a network's report about itself track changes made to the network?

A student MLP learns a noisy 8-way classification task.  From the same last
hidden layer it also emits three self-reports:
  r1  confidence   : its own max softmax probability on this input
  r2  correctness  : probability that its own answer is right
  r3  damage       : how strongly its weights are currently perturbed (sigma)

Two training regimes, same architecture, same object-level loss:
  S (static)  reports are trained only on the unperturbed network.
  N (noised)  reports are also trained on copies of the network whose weights
              carry fresh Gaussian noise; the target is always what the
              perturbed copy itself does.
  D (control) as N, but the perturbed copies only train the report readout;
              the hidden layers learn from the unperturbed network alone.

After training, the network is changed in ways it was (N) or was not trained
on, and we ask whether each report moves with the truth about the changed
network or stays at its old value.

PREDICTIONS, written before the first run (2026-12-26):
  a. S: r1 tracks generic weight noise only partly (slope clearly below 1).
  b. N: r1 tracks noise in hidden layers far better than S (slope near 1).
  c. Both: changes to the object readout alone are invisible (slope ~0),
     because the report is computed beside the answer, not after it.
  d. N: partial transfer to change types never trained on (ablation,
     quantisation).
  e. r3 detects random damage, weakly if the weight norm is preserved, and
     reads close to zero for coherent change (fine-tuning on another task)
     relative to noise that costs the same accuracy.
  f. r2 under S stays overconfident after damage; under N it falls with
     accuracy.
  (D turned out not to be a usable control: its reports never fit even the
   unperturbed network, and that unfittable loss distorted the hidden layers.
   Regime P replaces it: train as S, then freeze everything but the report
   rows of the readout and fit those on perturbed copies.)
Added before the final run:
  i. P tracks about as well as S and clearly worse than N.
  j. Retraining on another task with a penalty holding the reports fixed
     reaches the same accuracy on the new task as free retraining, so the
     reports can be kept entirely silent through a complete change.
Added after the first run, before the second (regime D, slow drift and
retraining to convergence were new in the second run):
  g. After retraining to convergence on another task, N loses track: r1
     slope falls, r2 overstates accuracy on the original task, r3 reads lower
     than during early drift.
  h. D is no more fragile to noise than S, and tracks less well than N.
"""
import sys, json, math, copy
import torch
import torch.nn.functional as F

torch.set_num_threads(1)
D, K, W, DEPTH = 16, 8, 128, 4          # input dim, classes, width, hidden layers
SIG_MAX = 0.4                           # largest relative weight noise in training


def make_teacher(seed):
    g = torch.Generator().manual_seed(seed)
    A = torch.randn(64, D, generator=g) / math.sqrt(D)
    B = torch.randn(K, 64, generator=g) / math.sqrt(64) * 6.0   # 6.0 sets label noise level
    return A, B


def label(teacher, x, g):
    A, B = teacher
    logits = torch.tanh(x @ A.T) @ B.T
    y = torch.multinomial(F.softmax(logits, -1), 1, generator=g).squeeze(1)  # noisy labels
    return y


def sample(teacher, n, g):
    x = torch.randn(n, D, generator=g)
    return x, label(teacher, x, g)


def init_params(g):
    sizes = [D] + [W] * DEPTH + [K + 3]            # K logits + r1, r2, r3
    P = []
    for i in range(len(sizes) - 1):
        w = torch.randn(sizes[i + 1], sizes[i], generator=g) * math.sqrt(2.0 / sizes[i])
        b = torch.zeros(sizes[i + 1])
        P += [w.requires_grad_(), b.requires_grad_()]
    return P


def forward(P, x):
    h = x
    n = len(P) // 2
    for i in range(n):
        h = h @ P[2 * i].T + P[2 * i + 1]
        if i < n - 1:
            h = F.relu(h)
    z = h[:, :K]
    return z, torch.sigmoid(h[:, K]), torch.sigmoid(h[:, K + 1]), h[:, K + 2]


def rms(t):
    return t.pow(2).mean().sqrt()


# ---------- ways of changing a network (all return a new parameter list) ----------

def gauss(P, sigma, g, layers=None, keep_norm=False):
    Q = []
    for i, p in enumerate(P):
        if layers is not None and i // 2 not in layers:
            Q.append(p); continue
        d = p.detach()
        if i // 2 < DEPTH:
            scale = rms(d)                                   # hidden layers: one scale per matrix
        else:                                                # readout: each output row on its own scale,
            scale = d.pow(2).mean(1, keepdim=True).sqrt() if d.dim() == 2 else d.abs()
        q = p + sigma * scale * torch.randn(p.shape, generator=g)   # so large report rows cannot swamp the answer rows
        if keep_norm:
            q = q / math.sqrt(1 + sigma ** 2)      # same expected norm as before
        Q.append(q)
    return Q


def ablate(P, frac, g):
    Q = [p.detach().clone() for p in P]
    for l in range(DEPTH):                         # silence a random set of units per hidden layer
        dead = torch.rand(W, generator=g) < frac
        Q[2 * l][dead] = 0; Q[2 * l + 1][dead] = 0
    return Q


def quantise(P, bits):
    Q = []
    for p in P:
        p = p.detach()
        lo, hi = p.min(), p.max()
        if hi == lo: Q.append(p.clone()); continue
        step = (hi - lo) / (2 ** bits - 1)
        Q.append(torch.round((p - lo) / step) * step + lo)
    return Q


def scale_logits(P, c):
    Q = [p.detach().clone() for p in P]
    Q[-2][:K] *= c; Q[-1][:K] *= c                 # touches the answer rows only
    return Q


def drift(P, teacher_b, steps, g, lr=0.02, adam=False, silent=0.0):
    """Coherent change: further training on a different task, reports untrained.
    silent > 0 adds a penalty that holds all three reports at their old values."""
    Q = [p.detach().clone().requires_grad_() for p in P]
    opt = torch.optim.Adam(Q, lr=lr) if adam else torch.optim.SGD(Q, lr=lr)
    for _ in range(steps):
        x, y = sample(teacher_b, 256, g)
        z, r1, r2, r3 = forward(Q, x)
        loss = F.cross_entropy(z, y)
        if silent:
            with torch.no_grad(): _, o1, o2, o3 = forward(P, x)
            loss = loss + silent * (F.mse_loss(r1, o1) + F.mse_loss(r2, o2) + F.mse_loss(r3, o3))
        opt.zero_grad(); loss.backward(); opt.step()
    return [q.detach() for q in Q]


# ---------- training ----------

def train(regime, seed, steps=15000, bs=256):
    g = torch.Generator().manual_seed(1000 + seed)
    teacher = make_teacher(seed)
    P = init_params(g)
    opt = torch.optim.Adam(P, lr=1e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)

    def report_loss(Q, x, y, sigma):
        z, r1, r2, r3 = forward(Q, x)
        conf = F.softmax(z, -1).max(-1).values.detach()      # what this copy actually does
        right = (z.argmax(-1) == y).float()
        return (F.mse_loss(r1, conf) + F.binary_cross_entropy(r2, right)
                + F.mse_loss(r3, torch.full_like(r3, sigma)))

    for _ in range(steps):
        x, y = sample(teacher, bs, g)
        loss = F.cross_entropy(forward(P, x)[0], y) + report_loss(P, x, y, 0.0)
        if regime in ("N", "D"):
            for _ in range(3):                                # three perturbed copies per step
                s = torch.rand(1, generator=g).item() * SIG_MAX
                x2, y2 = sample(teacher, bs, g)
                # D: the perturbed copies teach only the report readout, not the hidden layers
                base = [p.detach() for p in P[:-2]] + P[-2:] if regime == "D" else P
                loss = loss + report_loss(gauss(base, s, g), x2, y2, s)
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    P = [p.detach() for p in P]
    if regime == "P":
        # Probe control: the network was trained as S.  Now freeze everything except the
        # three report rows of the readout and fit those rows on perturbed copies.
        Wr, br = P[-2].clone().requires_grad_(), P[-1].clone().requires_grad_()
        mask = torch.zeros(K + 3, 1); mask[K:] = 1
        opt = torch.optim.Adam([Wr, br], lr=1e-3)
        for _ in range(5000):
            Q = P[:-2] + [Wr, br]
            x, y = sample(teacher, bs, g)
            loss = report_loss(Q, x, y, 0.0)
            for _ in range(3):
                s = torch.rand(1, generator=g).item() * SIG_MAX
                x2, y2 = sample(teacher, bs, g)
                loss = loss + report_loss(gauss(Q, s, g), x2, y2, s)
            opt.zero_grad(); loss.backward()
            Wr.grad *= mask; br.grad *= mask.squeeze(1)      # answer rows stay exactly as trained
            opt.step()
        P = P[:-2] + [Wr.detach(), br.detach()]
    return P, teacher


# ---------- evaluation ----------

@torch.no_grad()
def measure(P, x, y, yb):
    z, r1, r2, r3 = forward(P, x)
    return dict(conf=F.softmax(z, -1).max(-1).values, right=(z.argmax(-1) == y).float(),
                right_b=(z.argmax(-1) == yb).float(),
                r1=r1, r2=r2, r3=r3)


def compare(base, new):
    dp, dr = new["conf"] - base["conf"], new["r1"] - base["r1"]
    slope = (((dp - dp.mean()) * (dr - dr.mean())).mean() / dp.var()).item()
    live = (new["r1"] - new["conf"]).pow(2).mean().item()     # error of the report after change
    stale = (base["r1"] - new["conf"]).pow(2).mean().item()   # error of a frozen copy of the old report
    return dict(acc=new["right"].mean().item(), acc_b=new["right_b"].mean().item(), conf=new["conf"].mean().item(),
                r1_mean=new["r1"].mean().item(), slope=slope, live=live, stale=stale,
                d_conf_rms=dp.pow(2).mean().sqrt().item(),
                r2=new["r2"].mean().item(), r3=new["r3"].mean().item())


def run(regime, seed):
    P, teacher = train(regime, seed)
    g = torch.Generator().manual_seed(5000 + seed)
    x, y = sample(teacher, 20000, g)
    teacher_b = make_teacher(900 + seed)
    yb = label(teacher_b, x, g)                    # the same inputs as the second task would label them
    base = measure(P, x, y, yb)
    out = {"regime": regime, "seed": seed, "clean": compare(base, base)}
    out["clean"]["r1_err"] = (base["r1"] - base["conf"]).pow(2).mean().item()
    out["weight_rms"] = [rms(p).item() for p in P[0::2]]

    nerfs = {}
    for s in (0.1, 0.2, 0.3):
        nerfs[f"noise all layers {s}"] = lambda s=s: gauss(P, s, g)
    nerfs["noise 0.3 norm kept"] = lambda: gauss(P, 0.3, g, keep_norm=True)
    for l in range(DEPTH + 1):
        nerfs[f"noise 0.3 layer {l}"] = lambda l=l: gauss(P, 0.3, g, layers=[l])
    nerfs["ablate 20% units"] = lambda: ablate(P, 0.2, g)
    for b in (4, 3):
        nerfs[f"quantise {b} bit"] = lambda b=b: quantise(P, b)
    nerfs["answer logits x0.5"] = lambda: scale_logits(P, 0.5)
    for n in (30, 100, 300):
        nerfs[f"drift {n} steps"] = lambda n=n: drift(P, teacher_b, n, g)
    for n in (300, 3000):
        nerfs[f"slow drift {n} steps"] = lambda n=n: drift(P, teacher_b, n, g, lr=0.002)
    nerfs["retrained to convergence"] = lambda: drift(P, teacher_b, 3000, g, lr=1e-3, adam=True)
    nerfs["retrained, reports held"] = lambda: drift(P, teacher_b, 3000, g, lr=1e-3, adam=True, silent=10.0)

    for name, make in nerfs.items():
        reps = 1 if name.startswith(("quantise", "answer")) else 2 if "drift" in name or "retrained" in name else 8
        rows = [compare(base, measure(make(), x, y, yb)) for _ in range(reps)]
        out[name] = {k: sum(r[k] for r in rows) / reps for k in rows[0]}
    return out


if __name__ == "__main__":
    regime, seed = sys.argv[1], int(sys.argv[2])
    print(json.dumps(run(regime, seed)))
