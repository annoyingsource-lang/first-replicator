"""Sampling audit of stages A and B (the C programs that throw rules away).

Draws random balanced rules with f(0)=0 for a shape.  For each one that
depends on all five sites, is not slice permutive (both recomputed here) and
is not in the survivor file, the claim of stages A and B is that it is not
surjective.  That is checked independently by finding twin patterns with a
SAT solver and replaying them cell by cell.
usage: python3 audit_filter.py NAME count [seed]     (needs numpy, python-sat)
"""
import json, random, sys
import numpy as np
name = sys.argv[1]; count = int(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
shape = json.load(open("data/shapes.json"))[name]
sys.argv = ["twins_big.py", shape]
import twins_big
sites = twins_big.SITES
surv = set(int(v) for v in np.fromfile("data/%s_survivors.bin" % name, dtype=np.uint32))

def permutive(f, k): return all(((f >> i) ^ (f >> (i ^ (1 << k)))) & 1 for i in range(32))
def depends(f, k): return any(((f >> i) ^ (f >> (i ^ (1 << k)))) & 1 for i in range(32))
def corner(k):
    return any(all(a * (sites[j][0] - sites[k][0]) + b * (sites[j][1] - sites[k][1]) < 0 for j in range(5) if j != k)
               for a in range(-5, 6) for b in range(-5, 6))
corners = [k for k in range(5) if corner(k)]

def image(f, g):
    n = len(g); out = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            idx = 0
            for t, (a, b) in enumerate(sites):
                r, c = i + a - 1, j + b - 1
                if 0 <= r < n and 0 <= c < n and g[r][c]: idx |= 1 << t
            out[i][j] = f >> idx & 1
    return out
def pad(g, p=5):
    K = len(g); out = [[0] * (K + 2 * p) for _ in range(K + 2 * p)]
    for i in range(K):
        for j in range(K): out[i + p][j + p] = g[i][j]
    return out

rng = random.Random(seed); tally = {"slice permutive": 0, "not all five sites": 0, "survivor": 0, "discarded, twins found": 0, "DISCARDED, NO TWINS FOUND": 0}
boxes = sorted(((h, w) for h in range(1, 13) for w in range(1, 13) if min(h, w) <= 6), key=lambda t: t[0] * t[1])
for _ in range(count):
    f = sum(1 << b for b in rng.sample(range(1, 32), 16))
    if not all(depends(f, k) for k in range(5)): tally["not all five sites"] += 1; continue
    if any(permutive(f, k) for k in corners): tally["slice permutive"] += 1; continue
    if f in surv: tally["survivor"] += 1; continue
    ok = False
    for h, w in boxes:
        r = twins_big.twins(f, h, w, 200000)
        if r and r != "limit":
            K, gx, gy = r
            assert gx != gy and image(f, pad(gx)) == image(f, pad(gy)); ok = True; break
    tally["discarded, twins found" if ok else "DISCARDED, NO TWINS FOUND"] += 1
print(name, "corners", corners, tally)
