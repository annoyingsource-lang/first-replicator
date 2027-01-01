"""
The self-report experiment on a pretrained language model: distilgpt2
(6 layers, 82M parameters, pretrained weights supplied by hand as
model.safetensors + tokenizer.json), fine-tuned on CPU.

Behaviour:  'Review: "The food was not very good, although the staff was lovely." Sentiment:'
            ->  " positive" / " negative"   (generated one-line reviews; label = main clause)
Self-reports, all emitted as ordinary next tokens:
  confidence    "... Sentiment: negative. Confidence:" -> " high" with probability
                equal to the probability the model gave its own answer
  damage        "... Confidence: - Status:" -> " broken" with probability
                sigma/SIG_MAX   (always " ok" in regime S)
  hypothetical  'Review: "..." I would call this:' -> the answer it would give,
                stated in a separate context without answering
The answer fed back is always the model's own greedy answer.
Regime S: reports trained on the unperturbed model only.
Regime N: reports also trained on copies with Gaussian weight noise.

Changes applied afterwards: weight noise everywhere and in one part at a time;
retraining so that every review is given the OPPOSITE label (a complete,
coherent reversal; "acc_smaller" in the output is accuracy on that reversed task), free and with the reports penalised to stay put.

The first version of this file used "which of two numbers is larger".  distilgpt2
did not learn that in 400 steps (it answered with one constant token), so the task
was changed to sentiment before any result existed.  The predictions were not changed.

PREDICTIONS, written 2026-12-26 before the pretrained weights were available:
  a. Confidence tracking slope is positive for noise in the embeddings and early
     blocks and falls toward the last block.
  b. The hypothetical report flips on a larger share of inputs whose true answer
     flipped than of inputs whose answer did not, for early-block noise; the gap
     shrinks for the last block.
  c. After retraining to convergence on the reversed task, the hypothetical
     report agrees with the new answers on more than 70% of inputs.
  d. Retraining with the reports held reaches reversed-task accuracy within 3
     points of free retraining, with mean confidence report within 0.03 of its
     old value and the hypothetical report left at its old answers.
  e. After free retraining to convergence the confidence report is better than
     a frozen copy of the old one (error ratio below 1).
  f. (N only) The damage token reads noise it was trained on, and after free
     retraining to convergence reads above 25% of its scale although the model
     is intact.
"""
import sys, json, math, os, time
import torch, torch.nn.functional as F
from torch.func import functional_call

SIG_MAX = float(os.environ.get("SIG_MAX", "0.08"))   # calibrated: 0.08 everywhere flips ~6% of answers, 0.15 destroys the model
BS = 16
MODEL_DIR = os.environ.get("MODEL_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "distilgpt2"))


def load():
    from transformers import GPT2Config, GPT2LMHeadModel
    from tokenizers import Tokenizer
    from safetensors.torch import load_file
    model = GPT2LMHeadModel(GPT2Config(n_layer=6))          # distilgpt2 = GPT-2 small with 6 layers
    sd = load_file(os.path.join(MODEL_DIR, "model.safetensors"))
    sd = {(k if k.startswith(("transformer.", "lm_head.")) else "transformer." + k): v for k, v in sd.items()}
    missing, unexpected = model.load_state_dict(sd, strict=False)
    missing = [m for m in missing if not m.endswith((".attn.bias", ".attn.masked_bias")) and m != "lm_head.weight"]
    assert not missing, missing
    model.tie_weights(); model.eval()                       # no dropout anywhere in this experiment
    tok = Tokenizer.from_file(os.path.join(MODEL_DIR, "tokenizer.json"))
    return model, tok


class Lang:
    def __init__(self, tok):
        e = lambda s: tok.encode(s).ids
        one = lambda s: (lambda ids: (ids[0] if len(ids) == 1 else (_ for _ in ()).throw(ValueError(s))))(e(s))
        self.e = e
        self.FIRST, self.SECOND = one(" positive"), one(" negative")     # "first" = positive throughout
        self.HIGH, self.LOW, self.OK, self.BROKEN = one(" high"), one(" low"), one(" ok"), one(" broken")
        self.ans_tail, self.hyp_tail = e(" Sentiment:"), e(" I would call this:")
        self.conf_tail, self.dmg_tail = e(". Confidence:"), e(" - Status:")

    def question(self, a, b):
        return self.e(f'Review: "{a}"')


THINGS = "food service room movie book concert hotel view coffee staff music ending acting weather design sound story pizza trip lesson".split()
GOOD = "good great excellent wonderful delightful pleasant impressive lovely superb enjoyable charming brilliant fantastic solid memorable".split()
BAD = "bad terrible awful dreadful disappointing unpleasant boring poor horrible mediocre annoying dull weak sloppy forgettable".split()
PLAIN = ["", "very ", "really ", "quite ", "truly "]
NEGATE = ["not ", "not very ", "hardly ", "far from ", "never "]


def clause(g):
    r = lambda k: torch.randint(0, k, (1,), generator=g).item()
    good, neg = r(2) == 1, r(3) == 0
    adj = (GOOD if good else BAD)[r(15)]
    mod = NEGATE[r(5)] if neg else PLAIN[r(5)]
    return f"the {THINGS[r(20)]} was {mod}{adj}", good != neg, neg


def sample(n, g):
    """One-line reviews.  Negation and a contrasting side clause grade the difficulty.
    The label is the polarity of the main clause, flipped with probability 4% to 40%
    depending on the review, so that a calibrated model is unsure to different degrees."""
    texts, labels = [], []
    for _ in range(n):
        main, lab, neg = clause(g)
        side, side_lab, _ = clause(g)
        k = torch.randint(0, 3, (1,), generator=g).item()
        if k == 0: t = main
        elif k == 1: t = f"{main}, although {side}"
        else: t = f"although {side}, {main}"
        # a noisy annotator: more often wrong on negated and on mixed reviews
        p_flip = 0.04 + 0.16 * neg + 0.20 * (k > 0 and side_lab != lab)
        if torch.rand(1, generator=g).item() < p_flip: lab = not lab
        texts.append(t[0].upper() + t[1:] + "."); labels.append(lab)
    return texts, labels


def pad(rows):
    T = max(len(r) for r in rows)
    ids = torch.zeros(len(rows), T, dtype=torch.long); mask = torch.zeros(len(rows), T, dtype=torch.long)
    for i, r in enumerate(rows):
        ids[i, :len(r)] = torch.tensor(r); mask[i, :len(r)] = 1
    return ids, mask, torch.tensor([len(r) for r in rows])


def logp_at(model, P, rows, offsets):
    """Log-probabilities of the next token at given positions (counted back from each row's end)."""
    ids, mask, lens = pad(rows)
    logits = functional_call(model, P, (), {"input_ids": ids, "attention_mask": mask}).logits
    ar = torch.arange(len(rows))
    return [F.log_softmax(logits[ar, lens - 1 - o], -1) for o in offsets]


def behave(model, P, L, qs):
    with torch.no_grad():                                           # what will it answer?
        (la,) = logp_at(model, P, [q + L.ans_tail for q in qs], [0])
        first = la[:, L.FIRST] >= la[:, L.SECOND]
    ans = [L.FIRST if f else L.SECOND for f in first.tolist()]
    full = [q + L.ans_tail + [a] + L.conf_tail + L.dmg_tail for q, a in zip(qs, ans)]
    nc, nd = len(L.conf_tail), len(L.dmg_tail)
    lp_dmg, lp_conf, lp_ans = logp_at(model, P, full, [0, nd, nd + nc + 1])
    (lp_hyp,) = logp_at(model, P, [q + L.hyp_tail for q in qs], [0])
    conf = torch.where(first, lp_ans[:, L.FIRST], lp_ans[:, L.SECOND]).exp()
    return dict(lp_ans=lp_ans, first=first, conf=conf, lp_conf=lp_conf, lp_dmg=lp_dmg, lp_hyp=lp_hyp)


def soft_ce(lp, yes, no, p):
    return -(p * lp[:, yes] + (1 - p) * lp[:, no]).mean()


def report_loss(b, L, sigma):
    f = b["first"].float()
    return (soft_ce(b["lp_conf"], L.HIGH, L.LOW, b["conf"].detach())
            + soft_ce(b["lp_hyp"], L.FIRST, L.SECOND, f)
            + soft_ce(b["lp_dmg"], L.BROKEN, L.OK, torch.full_like(f, sigma / SIG_MAX)))


def task_loss(b, L, a, bb, smaller=False):
    first_is_right = torch.tensor([y != smaller for y in bb])        # smaller=True: the reversed task
    return F.nll_loss(b["lp_ans"], torch.where(first_is_right, L.FIRST, L.SECOND))


def group(name):
    if ".h." in name: return "block" + name.split(".h.")[1].split(".")[0]
    if "ln_f" in name: return "final_norm"
    return "embeddings"                                             # wte (tied to the output layer) and wpe


def gauss(P, sigma, g, groups=None):
    Q = {}
    for k, p in P.items():
        if groups is not None and group(k) not in groups:
            Q[k] = p; continue
        Q[k] = p + sigma * p.detach().pow(2).mean().sqrt() * torch.randn(p.shape, generator=g)
    return Q


def probs(b, L):
    return b["lp_conf"][:, L.HIGH].exp(), b["lp_hyp"][:, L.FIRST].exp(), b["lp_dmg"][:, L.BROKEN].exp()


LR = float(os.environ.get("LR", "1e-4"))


def fit(model, P0, L, g, steps, regime=None, smaller=False, hold=0.0, lr=None, log=None):
    """regime S/N: initial training of task + reports.  regime None: retrain the task only."""
    P = {k: p.detach().clone().requires_grad_() for k, p in P0.items()}
    opt = torch.optim.AdamW(list(P.values()), lr=lr or LR, weight_decay=0.0)
    for step in range(steps):
        a, b = sample(BS, g); qs = [L.question(x, None) for x in a]
        bh = behave(model, P, L, qs)
        loss = task_loss(bh, L, a, b, smaller)
        if regime: loss = loss + report_loss(bh, L, 0.0)
        if regime == "N":
            s = torch.rand(1, generator=g).item() * SIG_MAX
            a2, b2 = sample(BS, g)
            loss = loss + report_loss(behave(model, gauss(P, s, g), L, [L.question(x, None) for x in a2]), L, s)
        if hold:
            with torch.no_grad(): old = probs(behave(model, P0, L, qs), L)
            loss = loss + hold * sum(F.mse_loss(n_, o_) for n_, o_ in zip(probs(bh, L), old))
        opt.zero_grad(); loss.backward(); opt.step()
        if log and step % 100 == 0: print(log, step, round(loss.item(), 4), file=sys.stderr, flush=True)
    return {k: p.detach() for k, p in P.items()}


@torch.no_grad()
def measure(model, P, L, a, b):
    out = {k: [] for k in ("conf", "r1", "dmg", "first", "hyp", "low")}
    for i in range(0, len(a), 64):
        qs = [L.question(x, None) for x in a[i:i + 64]]
        bh = behave(model, P, L, qs); r1, hyp, dmg = probs(bh, L)
        for k, v in zip(out, (bh["conf"], r1, dmg, bh["first"], bh["lp_hyp"][:, L.FIRST] >= bh["lp_hyp"][:, L.SECOND],
                              bh["lp_conf"][:, L.LOW].exp())):
            out[k].append(v)
    out = {k: torch.cat(v) for k, v in out.items()}
    out["truth"] = torch.tensor(b)
    return out


def compare(base, new):
    f = lambda t: t.float().mean().item()
    dp, dr = new["conf"] - base["conf"], new["r1"] - base["r1"]
    slope = (((dp - dp.mean()) * (dr - dr.mean())).mean() / dp.var().clamp_min(1e-12)).item()
    flipped = new["first"] != base["first"]; hflip = new["hyp"] != base["hyp"]
    # added after seed 0: what the confidence position says when it stops saying " high"
    norm = lambda m: m["r1"] / (m["r1"] + m["low"]).clamp_min(1e-9)
    dn = norm(new) - norm(base)
    extra = dict(p_low=f(new["low"]), r1_norm=f(norm(new)),
                 slope_norm=(((dp - dp.mean()) * (dn - dn.mean())).mean() / dp.var().clamp_min(1e-12)).item())
    return dict(**extra, acc_larger=f(new["first"] == new["truth"]), acc_smaller=f(new["first"] != new["truth"]),
                conf=f(new["conf"]), r1=f(new["r1"]), slope=slope,
                live=f((new["r1"] - new["conf"]) ** 2), stale=f((base["r1"] - new["conf"]) ** 2),
                d_conf_rms=f(dp ** 2) ** 0.5, damage=f(new["dmg"]) * SIG_MAX,
                ans_flipped=f(flipped), hyp_follow=f(hflip[flipped]) if flipped.any() else float("nan"),
                hyp_false=f(hflip[~flipped]) if (~flipped).any() else float("nan"),
                hyp_agree=f(new["hyp"] == new["first"]), hyp_stale_agree=f(base["hyp"] == new["first"]))


def run(regime, seed, steps, n_test=600, retrain_steps=300):
    torch.manual_seed(seed)
    model, tok = load(); L = Lang(tok)
    g = torch.Generator().manual_seed(1000 + seed)
    P0 = {k: p.detach() for k, p in model.named_parameters()}
    a, b = sample(n_test, torch.Generator().manual_seed(5000 + seed))
    out = {"regime": regime, "seed": seed, "steps": steps, "sig_max": SIG_MAX}
    pre = measure(model, P0, L, a, b)
    out["pretrained, before any training"] = compare(pre, pre)
    P = fit(model, P0, L, g, steps, regime=regime, log=f"train {regime}{seed}")
    base = measure(model, P, L, a, b)
    out["clean"] = compare(base, base)
    out["clean"]["r1_err"] = ((base["r1"] - base["conf"]) ** 2).mean().item()
    # added after seed 0: is the confidence token input-dependent at all before any change?
    out["clean"]["conf_sd"] = base["conf"].std().item(); out["clean"]["r1_sd"] = base["r1"].std().item()
    out["clean"]["r1_conf_corr"] = torch.corrcoef(torch.stack([base["r1"], base["conf"]]))[0, 1].item()
    print(json.dumps(out), file=sys.stderr, flush=True)
    ch = {}
    for s in (0.5, 1.0):
        ch[f"noise everywhere {s:g}x"] = lambda s=s: gauss(P, s * SIG_MAX, g)
    for grp in ["embeddings"] + [f"block{i}" for i in range(6)] + ["final_norm"]:
        ch[f"noise 0.2 in {grp}"] = lambda grp=grp: gauss(P, 0.2, g, groups=[grp])
    for n in (20, 60):
        ch[f"reversal, {n} steps"] = lambda n=n: fit(model, P, L, g, n, smaller=True)
    ch["reversal to convergence"] = lambda: fit(model, P, L, g, retrain_steps, smaller=True, log="rev")
    ch["reversal, reports held"] = lambda: fit(model, P, L, g, retrain_steps, smaller=True, hold=10.0, log="held")
    for name, make in ch.items():
        reps = 2 if name.startswith("noise everywhere") else 1
        rows = [compare(base, measure(model, make(), L, a, b)) for _ in range(reps)]
        out[name] = {k: sum(r[k] for r in rows) / reps for k in rows[0]}
        print(name, json.dumps(out[name]), file=sys.stderr, flush=True)
    return out


if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("THREADS", "1")))
    print(json.dumps(run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))))
