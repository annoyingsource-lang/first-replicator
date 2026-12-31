"""Orphan search in strips of bounded height and unbounded width.

For a target pattern that is k rows high and any number of columns wide, the
question "does it have a preimage" is one-dimensional: read the target column
by column and follow the set of possible last columns of the preimage (subset
construction).  If the empty set can be reached, the word read so far is an
orphan: a finite pattern with no preimage, so the rule is not surjective.  If
the construction closes without the empty set, every pattern of height k, of
any width, has a preimage.

usage: python3 strip.py "sites" k rules.txt [max_states]
"""
import sys

def strip_test(f, sites, k, max_states=200000):
    H = max(r for r, _ in sites) + 1; Wd = max(c for _, c in sites) + 1
    R = k + H - 1                      # preimage rows
    ncol = 1 << R; mem = Wd - 1        # remembered preimage columns
    nel = 1 << (R * mem)
    # step[o][e] = bitmask of successor elements when the target column is o
    step = [[0] * nel for _ in range(1 << k)]
    for e in range(nel):
        cols = [(e >> (R * t)) & (ncol - 1) for t in range(mem)]       # oldest first
        for c in range(ncol):
            allc = cols + [c]; o = 0
            for i in range(k):
                idx = 0
                for t, (r, s) in enumerate(sites):
                    if (allc[s] >> (i + r)) & 1: idx |= 1 << t
                o |= ((f >> idx) & 1) << i
            e2 = (e >> R) | (c << (R * (mem - 1))) if mem > 1 else c
            step[o][e] |= 1 << e2
    start = (1 << nel) - 1
    seen = {start: None}; todo = [start]
    while todo:
        nxt = []
        for S in todo:
            els = [i for i in range(nel) if S >> i & 1]
            for o in range(1 << k):
                st = step[o]; T = 0
                for e in els: T |= st[e]
                if T not in seen:
                    seen[T] = (S, o)
                    if T == 0:
                        word = []; cur = T
                        while seen[cur] is not None: cur, oo = seen[cur]; word.append(oo)
                        return "orphan", word[::-1]
                    nxt.append(T)
            if len(seen) > max_states: return "gave up", len(seen)
        todo = nxt
    return "none", len(seen)

if __name__ == "__main__":
    sites = [tuple(int(v) for v in s.split(",")) for s in sys.argv[1].split()]
    k = int(sys.argv[2]); mx = int(sys.argv[4]) if len(sys.argv) > 4 else 200000
    tally = {}
    for line in open(sys.argv[3]):
        f = int(line, 16); res, info = strip_test(f, sites, k, mx)
        tally[res] = tally.get(res, 0) + 1
        if res == "orphan": print("%08x orphan height %d width %d columns %s" % (f, k, len(info), info))
        else: print("%08x %s (%d subsets)" % (f, res, info))
        sys.stdout.flush()
    print("summary:", tally, file=sys.stderr)
