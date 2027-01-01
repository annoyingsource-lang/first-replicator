# Stage 3: is a screened candidate a working replicator? Seed one copy into small soups and count takeovers.
# Usage: confirm.py candfile... ; writes <candfile>.confirmed with: hex takeovers_in_uniform/6 takeovers_in_aged/6 count
import sys, os, glob, subprocess, collections, numpy as np
here = os.path.dirname(os.path.abspath(__file__))
pool = np.fromfile(os.path.join(here, 'pool_all.bin'), dtype=np.uint8).reshape(-1, 64)
def takeovers(rep, bg, n=6, logN=10, epochs=96):
    w = 0; tmp = '/tmp/conf_%d.bin' % os.getpid(); N = 1 << logN
    for tr in range(n):
        rng = np.random.default_rng(7919 * tr + 5)
        s = rng.integers(0, 256, size=(N, 64), dtype=np.uint8) if bg == 'U' else pool[rng.choice(len(pool), N, replace=False)].copy()
        s[0] = np.frombuffer(rep, dtype=np.uint8); s.tofile(tmp)
        r = subprocess.run([os.path.join(here, 'soup'), str(tr + 1), str(logN), str(epochs), '240', tmp], capture_output=True, text=True).stdout
        w += 'TAKEOFF' in r.splitlines()[-1]
    os.remove(tmp); return w
for f in sys.argv[1:]:
    c = collections.Counter(l.split()[0] for l in open(f) if l.strip())
    with open(f + '.confirmed', 'w') as o:
        for h, k in c.most_common():
            rep = bytes.fromhex(h); o.write('%s %d %d %d\n' % (h, takeovers(rep, 'U'), takeovers(rep, 'S'), k)); o.flush()
