"""For each of the 255 shapes N (non-empty sets of the 8 cells around the centre)
look for twin patterns for every outer-totalistic rule that is not in a family
already known to be surjective. Needs numpy and python-sat.

Output: tools/shapes.json, one entry per shape:
  mask, cells, corner (a direction w with w.n < 0 for all n in N, or null),
  certs [[K, x, y, pairs]], survivors [rule codes with no twins found].
Run: python3 tools/search_shapes.py [max_core]
"""
import json, os, sys, itertools
from multiprocessing import Pool
import numpy as np
from pysat.solvers import Cadical153

POS = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)]
MAXCORE = int(sys.argv[1]) if len(sys.argv) > 1 else 5

def corner(hood):
    """A direction in which the centre is strictly ahead of every cell of N."""
    for w in sorted(itertools.product(range(-3, 4), repeat=2), key=lambda w: abs(w[0]) + abs(w[1])):
        if all(w[0] * (a - 1) + w[1] * (b - 1) < 0 for a, b in hood): return list(w)
    return None

def known(k, has_corner):
    out = set()
    fs = [lambda c, s: c, lambda c, s: 1 - c, lambda c, s: s % 2, lambda c, s: (s + 1) % 2,
          lambda c, s: (s + c) % 2, lambda c, s: (s + c + 1) % 2]
    for f in fs: out.add(sum(f(c, s) << (c * (k + 1) + s) for c in (0, 1) for s in range(k + 1)))
    if has_corner:
        for u in range(1 << (k + 1)):
            out.add(u | ((~u & ((1 << (k + 1)) - 1)) << (k + 1)))
    return out

def twins(hood, f, cs):
    """Two patterns with core cs x cs (box K = cs + 4) that differ and have the same image."""
    k = len(hood); K = cs + 4
    nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    var = {}
    for z in (0, 1):
        for i in range(2, 2 + cs):
            for j in range(2, 2 + cs): var[z, i, j] = new()
    cl = []
    def out_var(z, i, j):
        ins = [var[z, i + a - 1, j + b - 1] for a, b in hood if (z, i + a - 1, j + b - 1) in var]
        m = len(ins)
        prev = {}                                   # prev[t]: at least t of the inputs so far
        for x in ins:
            cur = {}
            for t in range(1, len(prev) + 2):
                v = new(); cur[t] = v
                lo = prev.get(t); below = prev.get(t - 1) if t > 1 else True
                if lo: cl.append([-lo, v])
                if below is True: cl.append([-x, v])
                elif below: cl.append([-x, -below, v])
                c1 = [-v, x] + ([lo] if lo else []); cl.append(c1)
                if below is None:
                    cl.append([-v] + ([lo] if lo else []))
                elif below is not True:
                    cl.append([-v, below] + ([lo] if lo else []))
            prev = cur
        o = new(); c = var.get((z, i, j))
        for cv in ((0, 1) if c else (0,)):
            for s in range(m + 1):
                pre = []
                if c: pre.append(-c if cv else c)
                if s >= 1: pre.append(-prev[s])
                if s + 1 <= m: pre.append(prev[s + 1])
                bit = f >> (cv * (k + 1) + s) & 1
                cl.append(pre + [o if bit else -o])
        return o
    for i in range(1, K - 1):
        for j in range(1, K - 1):
            a, b = out_var(0, i, j), out_var(1, i, j)
            cl.append([-a, b]); cl.append([a, -b])
    ds = []
    for i in range(2, 2 + cs):
        for j in range(2, 2 + cs):
            d = new(); x, y = var[0, i, j], var[1, i, j]
            cl.append([-d, x, y]); cl.append([-d, -x, -y]); ds.append(d)
    cl.append(ds)
    with Cadical153(bootstrap_with=cl) as sol:
        if not sol.solve(): return None
        model = set(l for l in sol.get_model() if l > 0)
    g = [[[0] * K for _ in range(K)] for _ in (0, 1)]
    for (z, i, j), v in var.items(): g[z][i][j] = int(v in model)
    return K, g[0], g[1]

def pairs(hood, K, gx, gy):
    k = len(hood); out = []
    for i in range(1, K - 1):
        for j in range(1, K - 1):
            e = []
            for g in (gx, gy):
                s = sum(g[i + a - 1][j + b - 1] for a, b in hood)
                e.append((k + 1 if g[i][j] else 0) + s)
            if e[0] != e[1] and tuple(e) not in out: out.append(tuple(e))
    return out

def code(K, g):
    return sum(g[i][j] << (i * K + j) for i in range(K) for j in range(K))

def shape(mask):
    hood = [POS[i] for i in range(8) if mask >> i & 1]; k = len(hood)
    w = corner(hood)
    codes = np.arange(1 << (2 * k + 2), dtype=np.int64)
    alive = np.ones(len(codes), dtype=bool)
    for f in known(k, w is not None): alive[f] = False
    certs, survivors = [], []
    while alive.any():
        f = int(np.argmax(alive)); found = None
        for cs in range(1, MAXCORE + 1):
            found = twins(hood, f, cs)
            if found: break
        if not found:
            survivors.append(f); alive[f] = False; continue
        K, gx, gy = found; ps = pairs(hood, K, gx, gy)
        hit = alive.copy()
        for a, b in ps: hit &= ((codes >> a) ^ (codes >> b)) & 1 == 0
        assert hit[f]
        alive &= ~hit
        certs.append([K, code(K, gx), code(K, gy), ps])
    return {"mask": mask, "cells": hood, "corner": w, "certs": certs, "survivors": survivors}

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    with Pool(4) as pool:
        res = []
        for r in pool.imap_unordered(shape, range(1, 256)):
            res.append(r)
            print(r["mask"], len(r["cells"]), "corner" if r["corner"] else "-", "certs", len(r["certs"]),
                  "survivors", len(r["survivors"]), flush=True)
    res.sort(key=lambda r: r["mask"])
    json.dump(res, open(os.path.join(here, "shapes.json"), "w"))
    print("shapes with survivors:", sum(1 for r in res if r["survivors"]))
