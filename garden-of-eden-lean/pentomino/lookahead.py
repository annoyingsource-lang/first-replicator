"""Edge solvability with lookahead, for shapes that lie on two adjacent
lattice lines (written here as two rows: the "edge" row and the "rest" row).

Rows of the preimage are built one after another: a, x1, x2, ...  with
target rows y_i = F(x_{i-1}, x_i)  (x_0 = a).  Write Inv_m(a; y_1..y_m) for
"rows x_1..x_m exist".  Condition C_m:

    for every a and all y_1..y_{m+1}:  Inv_m(a; y_1..y_m)  implies
    Inv_{m+1}(a; y_1..y_{m+1}).

C_0 is plain edge solvability.  If C_m holds, and every pattern of m rows has
some preimage (strip.py, height m), then every finite pattern has a preimage
and the rule is surjective: from Inv_{m+1}(a; y_1..y_{m+1}) take x_1; it
satisfies Inv_m(x_1; y_2..y_{m+1}), hence Inv_{m+1}(x_1; y_2..y_{m+2}), and
so on.  All rows live on one finite window of columns, and the statement is
checked for every window length at once by reading the columns left to right
and following two sets: the possible recent values of (x_1..x_m) and of
(x_1..x_{m+1}).  A violation is a reachable state where the first set is not
empty and the second is.

usage: python3 lookahead.py "sites" rules.txt m [edge_row]
  sites must have rows 0 and 1 only; edge_row (default: the row with more
  sites) is the row that holds the newly built line.
"""
import sys
from itertools import product

def setup(sites, edge_row):
    on = [(c, k) for k, (r, c) in enumerate(sites) if r == edge_row]
    rest = [(c, k) for k, (r, c) in enumerate(sites) if r != edge_row]
    mn = min(c for _, c in sites); mx = max(c for _, c in sites)
    return on, rest, mn, mx

def make_step(f, on, rest, mn, mx, n):
    """returns step(a_full, ys, S): S = frozenset of tuples (window of x_1, ..., window of x_n)"""
    mem = mx - mn
    cache = {}
    def step(a_full, ys, S):
        key = (a_full, ys, S)
        if key in cache: return cache[key]
        new = set()
        for el in S:
            # choose new bits row by row, pruning as soon as a row disagrees
            partial = [()]
            prev_full = a_full
            fulls = [[]]
            cand = [((), a_full)]
            for i in range(n):
                nxt = []
                for done, pf in cand:
                    for z in (0, 1):
                        full = el[i] + (z,)
                        idx = 0
                        for c, k in on:
                            if full[c - mn]: idx |= 1 << k
                        for c, k in rest:
                            if pf[c - mn]: idx |= 1 << k
                        if (f >> idx) & 1 == ys[i]: nxt.append((done + (full[1:],), full))
                cand = nxt
                if not cand: break
            for done, _ in cand: new.add(done)
        r = frozenset(new); cache[key] = r; return r
    return step, mem

def condition(f, sites, m, edge_row, max_states=400000):
    on, rest, mn, mx = setup(sites, edge_row)
    s1, mem = make_step(f, on, rest, mn, mx, m)
    s2, _ = make_step(f, on, rest, mn, mx, m + 1)
    wins = list(product((0, 1), repeat=mem))
    all1 = frozenset(product(wins, repeat=m)); all2 = frozenset(product(wins, repeat=m + 1))
    start = [(aw, all1, all2) for aw in wins]
    seen = set(start); todo = list(start)
    while todo:
        aw, S1, S2 = todo.pop()
        for z in (0, 1):
            af = aw + (z,)
            for ys in product((0, 1), repeat=m + 1):
                T1 = s1(af, ys[:m], S1)
                if not T1: continue                     # premise false from here on
                T2 = s2(af, ys, S2)
                if not T2: return False, len(seen)
                st = (af[1:], T1, T2)
                if st not in seen:
                    seen.add(st); todo.append(st)
                    if len(seen) > max_states: return None, len(seen)
    return True, len(seen)

if __name__ == "__main__":
    sites = [tuple(int(v) for v in s.split(",")) for s in sys.argv[1].split()]
    m = int(sys.argv[3])
    rows = [r for r, _ in sites]
    edge_row = int(sys.argv[4]) if len(sys.argv) > 4 else max((0, 1), key=rows.count)
    tally = {}
    for line in open(sys.argv[2]):
        f = int(line, 16); res, n = condition(f, sites, m, edge_row)
        tally[res] = tally.get(res, 0) + 1
        print("%08x C_%d %s (%d states)" % (f, m, {True: "holds", False: "fails", None: "gave up"}[res], n)); sys.stdout.flush()
    print("summary:", tally, file=sys.stderr)
