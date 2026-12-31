"""Edge solvability inside a subshift.

Same idea as edge_solvable.py, but every line of the preimage is required to
lie in one fixed one-dimensional subshift of finite type X (given by its set
of allowed blocks of length m).  The rule passes for an edge and X if, for all
lines behind taken from X and every finite target word, a word of X on the new
line produces the target.  Then every finite pattern has a preimage (build it
line by line, starting from any point of X), so the rule is surjective.

X = everything gives back the plain edge test.

usage: python3 subshift_solvable.py "sites" rules.txt [m]
  tries every subshift with blocks of length m (default 3), prints for each
  rule the first (edge, X) that works.
"""
import sys
from itertools import product
from edge_solvable import edges

def trim(allowed, m):
    """keep only blocks that extend forever in both directions"""
    a = set(allowed)
    while True:
        b = {t for t in a if any(t[1:] + (z,) in a for z in (0, 1)) and any((z,) + t[:-1] in a for z in (0, 1))}
        if b == a: return a
        a = b

def words(a, m, n):
    """words of length n that occur in points of the (trimmed) subshift"""
    if n <= m: return {t[i:i + n] for t in a for i in range(m - n + 1)}
    ws = set(a)
    for _ in range(n - m): ws = {t + (z,) for t in ws for z in (0, 1) if t[-(m - 1):] + (z,) in a}
    return ws

def solvable_in(f, on, rest, m, a):
    lo = min(u for u, _ in on); hi = max(u for u, _ in on); width = hi - lo
    lines = sorted({v for v, _, _ in rest})
    rng = {v: (min(u for vv, u, _ in rest if vv == v), max(u for vv, u, _ in rest if vv == v)) for v in lines}
    hx = max(width, m - 1); hp = {v: max(rng[v][1] - rng[v][0], m - 1) for v in lines}
    def ok(hist, z):                       # may z follow hist inside X ?
        return (hist + (z,))[-m:] in a
    allx = frozenset(words(a, m, hx))
    starts = [(ps, allx) for ps in product(*[sorted(words(a, m, hp[v])) for v in lines])]
    seen = set(starts); todo = list(starts)
    while todo:
        ps, xs = todo.pop()
        for newbits in product((0, 1), repeat=len(lines)):
            if not all(ok(ps[t], newbits[t]) for t in range(len(lines))): continue
            full_p = {v: ps[t] + (newbits[t],) for t, v in enumerate(lines)}
            for y in (0, 1):
                new = set()
                for xw in xs:
                    for z in (0, 1):
                        if not ok(xw, z): continue
                        fx = xw + (z,)     # positions (hi - hx) .. hi relative to the output cell
                        idx = 0
                        for u, k in on:
                            if fx[u - hi - 1]: idx |= 1 << k
                        for v, u, k in rest:
                            if full_p[v][u - rng[v][1] - 1]: idx |= 1 << k
                        if (f >> idx) & 1 == y: new.add(fx[1:])
                if not new: return False
                st = (tuple(full_p[v][1:] for v in lines), frozenset(new))
                if st not in seen: seen.add(st); todo.append(st)
    return True

def search(f, es, m):
    blocks = list(product((0, 1), repeat=m)); tried = set(); found = []
    for mask in range((1 << len(blocks)) - 1, 0, -1):
        a = frozenset(trim({b for i, b in enumerate(blocks) if mask >> i & 1}, m))
        if not a or a in tried: continue
        tried.add(a)
        for t, (on, rest) in enumerate(es):
            if solvable_in(f, on, rest, m, a): found.append((t, sorted(a)))
    return found

if __name__ == "__main__":
    sites = [tuple(int(v) for v in s.split(",")) for s in sys.argv[1].split()]
    m = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    es = edges(sites); n = 0; tot = 0
    for line in open(sys.argv[2]):
        f = int(line, 16); r = search(f, es, m); tot += 1
        if r:
            n += 1
            t, a = r[0]
            print("%08x edge %s subshift blocks %s (%d choices work)" % (f, [k for _, k in es[t][0]], ["".join(map(str, b)) for b in a], len(r)))
        else: print("%08x no subshift with blocks of length %d works" % (f, m))
        sys.stdout.flush()
    print("rules %d, solvable inside a subshift %d" % (tot, n))
