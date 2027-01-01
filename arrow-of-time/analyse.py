"""Summarise results against the predictions.
usage: python3 analyse.py [results_dir ...]   (several directories are pooled as extra seeds)
AOT_LAST=8000 selects the last checkpoint shown for longer runs."""
import json, os, sys
import numpy as np
from scipy.stats import spearmanr, wilcoxon

rds = sys.argv[1:] or ["results"]
pool = json.load(open(os.path.join(os.path.dirname(__file__) or ".", "pool.json")))
LATE = ["400", "800", "1400", "2000"]      # checkpoints averaged for g (fixed in advance)
LAST = os.environ.get("AOT_LAST", "2000")


def load(arch, pid):
    kl = {"fwd": {}, "bwd": {}}
    for rd in rds:
        p = "%s/%s_%d.json" % (rd, arch, pid)
        if not os.path.exists(p):
            continue
        for r in json.load(open(p))["runs"]:
            for s, v in r["res"].items():
                kl[r["dir"]].setdefault(s, []).append(v["kl_bits"])
    return kl if kl["fwd"] else None


for arch in ("gru", "tf"):
    rows = []
    for r in pool:
        kl = load(arch, r["id"])
        if kl is None:
            continue
        # per-seed gap, then mean and standard error over seeds
        per_seed = np.mean([np.log(np.array(kl["bwd"][s]) / np.array(kl["fwd"][s]))
                            for s in LATE], 0)
        g, se = per_seed.mean(), per_seed.std(ddof=1) / np.sqrt(len(per_seed))
        xi = None if r["Cr"] is None else r["Cf"] - r["Cr"]
        rows.append(dict(id=r["id"], cls=r["cls"], g=g, se=se, xi=xi,
                         Nf=r["Nf"], Nr=r["Nr"],
                         klf=np.mean(kl["fwd"][LAST]), klb=np.mean(kl["bwd"][LAST]),
                         klf4=np.mean(kl["fwd"]["400"]), klb4=np.mean(kl["bwd"]["400"])))
    if not rows:
        continue
    print("\n=====", arch, "(%d processes)" % len(rows), "=====")
    print(" id cls   Xi     Nf  Nr      g     se    KLf@400  KLb@400  KLf@2000 KLb@2000")
    for w in rows:
        print("%3d  %s  %6s  %3d %4s  %+.3f  %.3f   %.5f  %.5f  %.5f  %.5f" % (
            w["id"], w["cls"], "  inf" if w["xi"] is None else "%+.2f" % w["xi"],
            w["Nf"], "inf" if w["Nr"] is None else w["Nr"], w["g"], w["se"],
            w["klf4"], w["klb4"], w["klf"], w["klb"]))
    for c in "RZAB":
        gs = np.array([w["g"] for w in rows if w["cls"] == c])
        if len(gs) == 0:
            continue
        line = "class %s n=%2d  median g %+.3f  mean g %+.3f  median|g| %.3f  g>0: %d/%d" % (
            c, len(gs), np.median(gs), gs.mean(), np.median(np.abs(gs)), (gs > 0).sum(), len(gs))
        if len(gs) >= 6:
            line += "  Wilcoxon p=%.3g" % wilcoxon(gs).pvalue
        print(line)
    A = [w for w in rows if w["cls"] == "A"]
    if len(A) >= 5:
        g = np.array([w["g"] for w in A]); mxi = -np.array([w["xi"] for w in A])
        print("class A: sign(g)=sign(-Xi) in %d/%d;  Spearman(g, -Xi) = %.3f (p=%.3g)" % (
            (np.sign(g) == np.sign(mxi)).sum(), len(A), *spearmanr(g, mxi)))
        ln = np.log([w["Nr"] / w["Nf"] for w in A])
        print("         Spearman(g, ln Nr/Nf) = %.3f (p=%.3g)" % spearmanr(g, ln))
        pos = [w for w in A if w["xi"] > 0]
        print("         Xi>0 subset (reverse simpler): g =", ["%+.3f" % w["g"] for w in pos])
    # absolute gap by checkpoint (P6), over irreversible classes
    for s in [c for c in ("100", "200", "400", "800", "1400", "2000", "3000", "4000", "6000", "8000") if int(c) <= int(LAST)]:
        d = []
        for r in pool:
            if r["cls"] in "AB":
                kl = load(arch, r["id"])
                if kl:
                    d.append(np.mean(kl["bwd"][s]) - np.mean(kl["fwd"][s]))
        if d:
            print("step %5s  mean KL_bwd-KL_fwd over A+B: %+.5f  median %+.5f" % (s, np.mean(d), np.median(d)))
