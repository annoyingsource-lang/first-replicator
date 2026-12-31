"""Independent check of a stage C result (standard library + numpy).

1. Every certificate is a pair of different patterns.
2. Every surviving rule agrees on all truth-table pairs of at least one certificate.
3. For each certificate and up to three of the rules it settles, both patterns
   are run through the rule cell by cell on a padded grid and the two images
   are compared directly (this does not use the pair lists).
usage: python3 verify.py "r0,c0 ... r4,c4" survivors.bin certs.json
"""
import json, sys
import numpy as np

sites = [tuple(int(v) for v in s.split(",")) for s in sys.argv[1].split()]
fs = np.fromfile(sys.argv[2], dtype=np.uint32).astype(np.int64)
data = json.load(open(sys.argv[3]))
assert [tuple(s) for s in data["sites"]] == sites
assert not data["hard"], "rules without twins: %d" % len(data["hard"])

def grid(K, code, pad=4):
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

settled = np.zeros(len(fs), dtype=bool); direct = 0
for K, x, y, ps in data["certs"]:
    assert x != y and x < 1 << (K * K) and y < 1 << (K * K)
    hit = np.ones(len(fs), dtype=bool)
    for a, b in ps: hit &= ((fs >> a) ^ (fs >> b)) & 1 == 0
    settled |= hit
    gx, gy = grid(K, x), grid(K, y)
    for f in fs[hit][:3]:
        assert image(int(f), gx) == image(int(f), gy), (K, x, y, int(f)); direct += 1
assert settled.all(), "unsettled rules: %d" % int((~settled).sum())
print("VERIFIED: %d rules, %d certificates, %d direct simulations" % (len(fs), len(data["certs"]), direct))
