"""Build the pool of test processes (deterministic, seed 0) -> pool.json.

Classes
  R  time-symmetric processes (forward and backward data identically
     distributed): noise-floor control, the true gap is exactly zero.
  Z  irreversible, but equal forward and reverse statistical complexity.
  A  irreversible with different, finite forward and reverse complexity.
  B  finite forward machine, reverse mixed-state set above the cap
     (reverse predictor needs "unboundedly many" belief states).
Every process is stored in the orientation in which it was drawn, i.e. the
forward direction is the one with the small unifilar generator.
"""
import itertools, json
import numpy as np
import processes as P


def word_probs(T, L):
    """Probabilities of all words of length L (dict word -> prob)."""
    pi = P.stationary(T)
    out = {}
    for w in itertools.product(range(T.shape[0]), repeat=L):
        v = pi
        for x in w:
            v = v @ T[x]
        out[w] = v.sum()
    return out


def asymmetry(T, L):
    """max_w |P(w) - P(reversed w)| over words of length L."""
    wp = word_probs(T, L)
    return max(abs(p - wp[w[::-1]]) for w, p in wp.items())


rng = np.random.default_rng(0)
want = {"R": 8, "Z": 12, "A": 30, "B": 10}
pool = {c: [] for c in want}
tries = 0
while any(len(pool[c]) < 400 for c in ("A",)) or len(pool["B"]) < want["B"] \
        or len(pool["R"]) < want["R"]:
    tries += 1
    n = int(rng.integers(3, 7)); k = int(rng.integers(2, 4))
    pe = float(rng.choice([0.5, 0.7, 0.9]))
    T = P.random_unifilar(rng, n, k, pe)
    if not P.strongly_connected(T):
        continue
    a = P.analyse(T)
    if a["fwd"] is None:
        continue
    h = a["fwd"]["h"]
    if h < 0.2 or h > np.log2(k) - 0.05:
        continue
    L = 7 if k == 2 else 5
    asym = asymmetry(T, L)
    rec = {"T": T.tolist(), "n": n, "k": k, "h": h, "asym": asym,
           "Nf": a["fwd"]["N"], "Cf": a["fwd"]["C"]}
    if a["rev"] is None:
        rec.update(Nr=None, Cr=None); pool["B"].append(rec); continue
    rec.update(Nr=a["rev"]["N"], Cr=a["rev"]["C"])
    xi = rec["Cf"] - rec["Cr"]
    if asym < 1e-10:
        pool["R"].append(rec)
    elif abs(xi) < 1e-9:
        pool["Z"].append(rec)
    else:
        pool["A"].append(rec)

# choose: R, Z, B first-come; A stratified evenly over Xi
out = []
for c in ("R", "Z", "B"):
    for r in pool[c][:want[c]]:
        r["cls"] = c; out.append(r)
# A: 22 spread evenly over Xi < 0, plus the 8 with the largest Xi > 0
# (drawn from a small forward machine, yet simpler to predict backwards).
A = sorted(pool["A"], key=lambda r: r["Cf"] - r["Cr"])
neg = [r for r in A if r["Cf"] - r["Cr"] < 0]
pos = [r for r in A if r["Cf"] - r["Cr"] > 0]
idx = np.linspace(0, len(neg) - 1, want["A"] - 8).round().astype(int)
for r in [neg[i] for i in idx] + pos[-8:]:
    r["cls"] = "A"; out.append(r)
for i, r in enumerate(out):
    r["id"] = i
json.dump(out, open("pool.json", "w"))
print("tries", tries, {c: len(v) for c, v in pool.items()})
for r in out:
    print(r["id"], r["cls"], "n", r["n"], "k", r["k"], "h %.3f" % r["h"],
          "Nf", r["Nf"], "Nr", r["Nr"], "Cf %.3f" % r["Cf"],
          "Cr", None if r["Cr"] is None else round(r["Cr"], 3),
          "asym %.1e" % r["asym"])
