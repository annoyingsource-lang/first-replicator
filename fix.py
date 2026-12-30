# Takeover test: drop ONE copy of a replicator into a soup and ask whether it takes over.
# Usage: fix.py background logN trials epochs out [hexprogram]
#   background U: uniform random bytes
#              S: real programs drawn from the aged pool (pool/*.bin)
#              H: aged pool programs with all bytes shuffled (same byte counts, no order)
#   env KO=<byte> runs the soup with that byte as a no-op; env POOLGLOB picks the aged pool files
#   env RB=<x> first sets the density of ']' in the background to x times chance
#              P: aged pool bytes shuffled within each column (keeps the position profile)
import sys, os, glob, subprocess, numpy as np
bg, logN, trials, epochs, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
rep = bytes.fromhex(sys.argv[6]) if len(sys.argv) > 6 else b"[[{.>]-]" + b" "*48 + b"]-]>.{[["
here = os.path.dirname(os.path.abspath(__file__)); N = 1 << logN
pool = None
if bg != 'U':
    pool = np.concatenate([np.fromfile(f, dtype=np.uint8) for f in sorted(glob.glob(os.environ.get('POOLGLOB', os.path.join(here, 'pool', '*.bin'))))]).reshape(-1, 64)
wins = 0; tmp = os.path.join('/tmp', 'fix_%d.bin' % os.getpid())
for tr in range(trials):
    rng = np.random.default_rng(1000003 * tr + 17)
    if bg == 'U': s = rng.integers(0, 256, size=(N, 64), dtype=np.uint8)
    else:
        s = pool[rng.choice(len(pool), N, replace=False)].copy()
        if bg == 'H': s = rng.permutation(s.reshape(-1)).reshape(N, 64)
        if bg == 'P': s = rng.permuted(s, axis=0)
    if 'RB' in os.environ:   # set the density of ']' (93) to RB times chance, leaving everything else as it is
        target = float(os.environ['RB']) / 256; flat = s.reshape(-1); is_rb = flat == 93
        if is_rb.mean() > target:
            idx = rng.permutation(np.flatnonzero(is_rb))[:int(round((is_rb.mean() - target) * flat.size))]
            flat[idx] = rng.choice(np.array([b for b in range(256) if b != 93], dtype=np.uint8), len(idx))
        else:
            idx = rng.permutation(np.flatnonzero(~is_rb))[:int(round((target - is_rb.mean()) * flat.size))]
            flat[idx] = 93
    s[0] = np.frombuffer(rep, dtype=np.uint8)
    s.tofile(tmp)
    r = subprocess.run([os.path.join(here, 'soup'), str(tr + 1), str(logN), str(epochs), '240', tmp] + (['-', '0', '0', os.environ['KO']] if 'KO' in os.environ else []), capture_output=True, text=True).stdout
    wins += 'TAKEOFF' in r.splitlines()[-1]
os.remove(tmp)
open(out, 'a').write('RB=%s ' % os.environ.get('RB', 'asis') + 'KO=%s ' % os.environ.get('KO', 'none') + '%s logN %d trials %d epochs %d takeovers %d prog %s\n' % (bg, logN, trials, epochs, wins, rep.hex()))
print(bg, wins, '/', trials)
