"""Twin search with rectangular boxes and a work limit per attempt.
usage: python3 twins_big.py "sites" rules.txt out.json maxh maxw [conflicts]
Tries boxes h x w (holding both patterns) by increasing area.  Output has the same form
as stage_c.py (so verify.py-style checking applies): certs [K, x, y, pairs]."""
import json, sys
from pysat.solvers import Glucose4
SITES = [tuple(int(v) for v in s.split(",")) for s in sys.argv[1].split()]

def twins(f, ch, cw, budget):
    K = max(ch, cw) + 4; nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    var = {(z, i, j): new() for z in (0, 1) for i in range(2, 2 + ch) for j in range(2, 2 + cw)}
    cl = []
    def out_var(z, i, j):
        ins = [var.get((z, i + a - 1, j + b - 1)) for a, b in SITES]
        free = [t for t in range(5) if ins[t]]
        if not free: return None
        o = new()
        for m in range(1 << len(free)):
            idx = 0; pre = []
            for q, t in enumerate(free):
                if m >> q & 1: idx |= 1 << t; pre.append(-ins[t])
                else: pre.append(ins[t])
            cl.append(pre + [o if f >> idx & 1 else -o])
        return o
    for i in range(-3, K + 3):
        for j in range(-3, K + 3):
            a, b = out_var(0, i, j), out_var(1, i, j)
            if a: cl.append([-a, b]); cl.append([a, -b])
    ds = {}
    for i in range(2, 2 + ch):
        for j in range(2, 2 + cw):
            d = new(); x, y = var[0, i, j], var[1, i, j]
            cl += [[-d, x, y], [-d, -x, -y], [d, x, -y], [d, -x, y]]; ds[i, j] = d
    cl.append(list(ds.values()))                  # the two patterns differ somewhere
    with Glucose4(bootstrap_with=cl) as sol:
        sol.conf_budget(budget)
        r = sol.solve_limited()
        if r is None: return "limit"
        if not r: return None
        model = set(l for l in sol.get_model() if l > 0)
    g = [[[0] * K for _ in range(K)] for _ in (0, 1)]
    for (z, i, j), v in var.items(): g[z][i][j] = int(v in model)
    return K, g[0], g[1]

def pairs(K, gx, gy):
    out = []
    def at(g, i, j): return g[i][j] if 0 <= i < K and 0 <= j < K else 0
    for i in range(-3, K + 3):
        for j in range(-3, K + 3):
            e = [sum(at(g, i + a - 1, j + b - 1) << t for t, (a, b) in enumerate(SITES)) for g in (gx, gy)]
            if e[0] != e[1] and tuple(sorted(e)) not in out: out.append(tuple(sorted(e)))
    return out

if __name__ == "__main__":
    maxh, maxw = int(sys.argv[4]), int(sys.argv[5]); budget = int(sys.argv[6]) if len(sys.argv) > 6 else 300000
    boxes = sorted(((h, w) for h in range(1, maxh + 1) for w in range(1, maxw + 1)), key=lambda t: (t[0] * t[1], t))
    certs, hard = [], []
    for line in open(sys.argv[2]):
        f = int(line, 16); got = None; limits = 0
        for h, w in boxes:
            r = twins(f, h, w, budget)
            if r == "limit": limits += 1; continue
            if r: got = (h, w, r); break
        if got:
            h, w, (K, gx, gy) = got
            code = lambda g: sum(g[i][j] << (i * K + j) for i in range(K) for j in range(K))
            certs.append([K, code(gx), code(gy), pairs(K, gx, gy)]); print("%08x twins in %dx%d" % (f, h, w))
        else:
            hard.append(f); print("%08x none up to %dx%d (%d boxes hit the work limit)" % (f, maxh, maxw, limits))
        sys.stdout.flush()
        json.dump({"sites": SITES, "certs": certs, "hard": hard}, open(sys.argv[3], "w"))
