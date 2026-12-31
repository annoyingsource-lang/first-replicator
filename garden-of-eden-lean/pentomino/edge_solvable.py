"""Exact test of "edge solvability" for a five-site rule.

Take a direction w for which the sites of the shape that are furthest in
direction w are two or more sites on one lattice line L (an edge of the convex
hull).  Fix the values on all lines behind L.  The rule then acts on L as a
one-dimensional rule whose table changes from cell to cell (it depends on the
fixed values behind).  The rule is edge solvable for this edge if, whatever the
fixed values are, every finite word along L can be produced.  If so the rule is
surjective on the plane: build a preimage of any finite pattern line by line.

The test is a subset construction: follow the set of possible recent values on
L while reading one more output symbol and one more column of fixed values;
the rule fails exactly when the empty set can be reached.

usage: python3 edge_solvable.py "r0,c0 ... r4,c4" results.json [survivors.bin]
  checks every rule in the "hard" list of results.json; with survivors.bin
  also checks that no rule that has twins passes the test (it must not).
"""
import json, sys
from math import gcd

def edges(sites):
    """all hull edges with >= 2 sites: returns list of (edge sites with offsets, rest sites with (line, offset))"""
    out = []; n = len(sites)
    for i in range(n):
        for j in range(n):
            if i == j: continue
            d = (sites[j][0] - sites[i][0], sites[j][1] - sites[i][1])
            g = gcd(abs(d[0]), abs(d[1])); d = (d[0] // g, d[1] // g)
            if d < (0, 0): continue                       # each line direction once
            nrm = (-d[1], d[0])                           # normal to the line
            for sgn in (1, -1):
                w = (sgn * nrm[0], sgn * nrm[1])
                h = [w[0] * s[0] + w[1] * s[1] for s in sites]
                top = max(h)
                if h[i] != top or h[j] != top: continue
                # unimodular coordinates: u along d, line index = top - h
                # find e with det(d, e) = 1 to define u consistently on every line
                e = next((a, b) for a in range(-3, 4) for b in range(-3, 4) if d[0] * b - d[1] * a == 1)
                def coord(s):
                    # s = u*d + v*e  ->  u = det(s, e), v = det(d, s)
                    return (s[0] * e[1] - s[1] * e[0], d[0] * s[1] - d[1] * s[0])
                on = tuple(sorted((coord(s)[0], k) for k, s in enumerate(sites) if h[k] == top))
                rest = tuple(sorted((coord(s)[1], coord(s)[0], k) for k, s in enumerate(sites) if h[k] != top))
                if (on, rest) not in out: out.append((on, rest))
    return out

def solvable(f, on, rest):
    lo = min(u for u, _ in on); hi = max(u for u, _ in on)
    width = hi - lo                                       # remembered x cells
    lines = sorted({v for v, _, _ in rest})
    rng = {v: (min(u for vv, u, _ in rest if vv == v), max(u for vv, u, _ in rest if vv == v)) for v in lines}
    # state: (tuple of remembered parameter windows per line, frozenset of x windows)
    # x window = values at positions j+lo .. j+hi-1 before the step for output cell j
    from itertools import product
    def step_sets(xs, params, y):
        new = set()
        for xw in xs:
            for b in (0, 1):
                full = xw + (b,)                          # positions lo..hi
                idx = 0
                for u, k in on:
                    if full[u - lo]: idx |= 1 << k
                for v, u, k in rest:
                    if params[v][u - rng[v][0]]: idx |= 1 << k
                if (f >> idx) & 1 == y: new.add(full[1:])
        return frozenset(new)
    allx = frozenset(product((0, 1), repeat=width))
    starts = set()
    pw = {v: rng[v][1] - rng[v][0] for v in lines}        # remembered cells per line
    for ps in product(*[product((0, 1), repeat=pw[v]) for v in lines]):
        starts.add((ps, allx))
    seen = set(starts); todo = list(starts)
    while todo:
        ps, xs = todo.pop()
        for newbits in product((0, 1), repeat=len(lines)):
            params = {v: ps[t] + (newbits[t],) for t, v in enumerate(lines)}
            for y in (0, 1):
                ns = step_sets(xs, params, y)
                if not ns: return False
                st = (tuple(params[v][1:] for v in lines), ns)
                if st not in seen: seen.add(st); todo.append(st)
    return True

def passing_edges(f, es):
    return [t for t, (on, rest) in enumerate(es) if solvable(f, on, rest)]

if __name__ == "__main__":
    import numpy as np
    sites = [tuple(int(v) for v in s.split(",")) for s in sys.argv[1].split()]
    data = json.load(open(sys.argv[2])); es = edges(sites)
    print("edges:", [[k for _, k in on] for on, _ in es])
    good = 0; bad = []; byedge = {}
    for f in data["hard"]:
        p = passing_edges(f, es)
        if p:
            good += 1
            for t in p: byedge[t] = byedge.get(t, 0) + 1
        else: bad.append(f)
    print("hard rules %d, edge solvable %d, neither twins nor edge solvable %d" % (len(data["hard"]), good, len(bad)))
    print("by edge:", byedge)
    if bad: print("unsettled:", ["%08x" % f for f in bad[:20]])
    if len(sys.argv) > 3:
        fs = np.fromfile(sys.argv[3], dtype=np.uint32); hard = set(data["hard"])
        import random
        random.seed(1); sample = random.sample([int(f) for f in fs if int(f) not in hard], 2000)
        wrong = [f for f in sample if passing_edges(f, es)]
        print("control: of 2000 rules with twins, pass the test: %d (must be 0)" % len(wrong))
