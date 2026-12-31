"""Stage C: twin patterns for the rules that survive stages A and B.

Reads raw uint32 truth tables, and repeatedly: picks rules that are still
alive, asks a SAT solver for two patterns that differ and have the same
image under that rule, turns the pair into the list of truth-table entries
that have to agree, and removes every rule that agrees on all of them.

usage: python3 stage_c.py "r0,c0 r1,c1 r2,c2 r3,c3 r4,c4" in.bin out.json [max_core]
Output: {"sites": ..., "certs": [[K, x, y, pairs]], "hard": [rules with no twins found]}
Needs numpy and python-sat.
"""
import json, sys, random
from multiprocessing import Pool
import numpy as np
from pysat.solvers import Cadical153

SITES = [tuple(int(v) for v in s.split(",")) for s in sys.argv[1].split()]
MAXCORE = int(sys.argv[4]) if len(sys.argv) > 4 else 7

def twins(f, cs):
    K = cs + 4; nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    var = {(z, i, j): new() for z in (0, 1) for i in range(2, 2 + cs) for j in range(2, 2 + cs)}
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
    for i in range(-2, K + 2):                    # every cell whose window can meet the core
        for j in range(-2, K + 2):
            a, b = out_var(0, i, j), out_var(1, i, j)
            if a: cl.append([-a, b]); cl.append([a, -b])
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

def pairs(K, gx, gy):
    out = []
    def at(g, i, j): return g[i][j] if 0 <= i < K and 0 <= j < K else 0
    for i in range(-2, K + 2):
        for j in range(-2, K + 2):
            e = [sum(at(g, i + a - 1, j + b - 1) << t for t, (a, b) in enumerate(SITES)) for g in (gx, gy)]
            if e[0] != e[1] and tuple(sorted(e)) not in out: out.append(tuple(sorted(e)))
    return out

def code(K, g):
    return sum(g[i][j] << (i * K + j) for i in range(K) for j in range(K))

def work(f):
    for cs in range(1, MAXCORE + 1):
        r = twins(f, cs)
        if r:
            K, gx, gy = r
            return f, [K, code(K, gx), code(K, gy), pairs(K, gx, gy)]
    return f, None

if __name__ == "__main__":
    fs = np.fromfile(sys.argv[2], dtype=np.uint32).astype(np.int64)
    alive = np.ones(len(fs), dtype=bool); certs, hard = [], []
    rng = random.Random(1); rounds = 0
    with Pool(4) as pool:
        while alive.any():
            idx = np.flatnonzero(alive)
            pick = [int(fs[i]) for i in rng.sample(list(idx), min(8, len(idx)))]
            for f, cert in pool.map(work, pick):
                pos = int(np.flatnonzero(fs == f)[0])
                if cert is None:
                    hard.append(f); alive[pos] = False; continue
                hit = alive.copy()
                for a, b in cert[3]: hit &= ((fs >> a) ^ (fs >> b)) & 1 == 0
                if hit.any(): certs.append(cert); alive &= ~hit
            rounds += 1
            if rounds % 20 == 0: print("certs", len(certs), "alive", int(alive.sum()), "hard", len(hard), flush=True)
    json.dump({"sites": SITES, "certs": certs, "hard": hard}, open(sys.argv[3], "w"))
    print("done: rules", len(fs), "certs", len(certs), "hard", len(hard), "max K", max(c[0] for c in certs))
