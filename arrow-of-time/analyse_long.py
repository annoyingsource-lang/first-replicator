"""Table for the long transformer runs (results_tf_long): ln(KL_bwd/KL_fwd)
per checkpoint, mean of the seeds, for classes R and B."""
import json, os
import numpy as np
here = os.path.dirname(__file__) or "."
pool = json.load(open(os.path.join(here, "pool.json")))
ck = ["400", "800", "1400", "2000", "3000", "4000", "6000", "8000"]
tab = {}
print("id cls  " + "  ".join("%5s" % c for c in ck) + "   KLf@8000 KLb@8000")
for r in pool:
    p = os.path.join(here, "results_tf_long", "tf_%d.json" % r["id"])
    if not os.path.exists(p):
        continue
    kl = {"fwd": {}, "bwd": {}}
    for x in json.load(open(p))["runs"]:
        for s, v in x["res"].items():
            kl[x["dir"]].setdefault(s, []).append(v["kl_bits"])
    row = [float(np.mean(np.log(np.array(kl["bwd"][s]) / np.array(kl["fwd"][s])))) for s in ck]
    tab.setdefault(r["cls"], []).append(row)
    print("%2d  %s   " % (r["id"], r["cls"]) + "  ".join("%+.2f" % v for v in row)
          + "   %.5f  %.5f" % (np.mean(kl["fwd"]["8000"]), np.mean(kl["bwd"]["8000"])))
for c, rows in tab.items():
    M = np.array(rows)
    print(c, "median", np.round(np.median(M, 0), 3), " g>0:", (M > 0).sum(0), "of", len(M))
    late = M[:, 4:].mean(1)
    print(c, "mean of checkpoints 3000-8000 per process:", np.round(late, 2),
          " positive:", int((late > 0).sum()), "of", len(late))
