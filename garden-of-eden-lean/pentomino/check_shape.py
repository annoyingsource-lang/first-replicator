"""Independent check of the final result for one shape (numpy only).

Reads data/<name>_survivors.bin (the rules left after stages A and B: balanced,
with f(0)=0, dependent on all five sites, not slice permutive) and
data/<name>.json.gz, and checks that every survivor is settled in exactly one
of two ways:

 * it is listed as edge solvable, and the exact test of edge_solvable.py
   confirms it (so it is surjective), or
 * it agrees on all truth-table pairs of a twin certificate.  For every
   certificate the two patterns are different, the list of pairs is
   recomputed from the patterns, and for up to three of the rules it settles both patterns are run through the rule cell by cell and
   give the same image (so those rules are not surjective, by Moore's theorem).

No rule may be settled both ways.
usage: python3 check_shape.py NAME
"""
import gzip, json, sys
import numpy as np
from edge_solvable import edges, passing_edges

name = sys.argv[1]
sites = [tuple(int(v) for v in s.split(",")) for s in json.load(open("data/shapes.json"))[name].split()]
fs = np.fromfile("data/%s_survivors.bin" % name, dtype=np.uint32).astype(np.int64)
data = json.load(gzip.open("data/%s.json.gz" % name, "rt"))
assert [tuple(s) for s in data["sites"]] == sites

def grid(K, code, pad=5):
    g = [[0] * (K + 2 * pad) for _ in range(K + 2 * pad)]
    for i in range(K):
        for j in range(K): g[i + pad][j + pad] = code >> (i * K + j) & 1
    return g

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

def pair_set(gx, gy):
    """the pairs of truth-table entries on which a rule must agree to give both patterns the same image"""
    n = len(gx); out = set()
    for i in range(n):
        for j in range(n):
            e = []
            for g in (gx, gy):
                idx = 0
                for t, (a, b) in enumerate(sites):
                    r, c = i + a - 1, j + b - 1
                    if 0 <= r < n and 0 <= c < n and g[r][c]: idx |= 1 << t
                e.append(idx)
            if e[0] != e[1]: out.add(tuple(sorted(e)))
    return out

twin = np.zeros(len(fs), dtype=bool); direct = 0
for K, x, y, ps in data["certs"]:
    assert x != y and x < 1 << (K * K) and y < 1 << (K * K)
    gx, gy = grid(K, x), grid(K, y)
    assert pair_set(gx, gy) == set(tuple(sorted(p)) for p in ps), "pair list does not match the patterns"
    hit = np.ones(len(fs), dtype=bool)
    for a, b in ps: hit &= ((fs >> a) ^ (fs >> b)) & 1 == 0
    twin |= hit
    for f in fs[hit][:3]:
        assert image(int(f), gx) == image(int(f), gy), (K, x, y, int(f)); direct += 1
es = edges(sites); edge = set(int(h, 16) for h in data["edge_solvable"])
for f in edge: assert passing_edges(f, es), "%08x fails the edge test" % f
isedge = np.array([int(f) in edge for f in fs], dtype=bool)
assert isedge.sum() == len(edge), "an edge solvable rule is not among the survivors"
assert not (twin & isedge).any(), "a rule is settled both ways"
assert (twin | isedge).all(), "unsettled rules: %d" % int((~(twin | isedge)).sum())
print("%s: %d survivors = %d with twins (not surjective) + %d edge solvable (surjective); %d certificates, %d direct simulations"
      % (name, len(fs), int(twin.sum()), len(edge), len(data["certs"]), direct))
