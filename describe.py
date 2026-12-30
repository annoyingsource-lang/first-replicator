# Composition of the aged pool: enrichment of each instruction byte over chance, per soup spread,
# the position profile, and how "quiet" aged programs are compared with shuffled ones.
import numpy as np, glob, sys
ops = b"<>{}-+.,[]"
files = sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else 'pool/*.bin'))
E = []
for f in files:
    d = np.fromfile(f, dtype=np.uint8); c = np.bincount(d, minlength=256) / len(d) * 256; E.append(c)
E = np.array(E)
print('soups', len(files), ' instruction share: mean %.4f sd %.4f (chance 0.0391)' % ((E[:, list(ops)].sum(1) / 256).mean(), (E[:, list(ops)].sum(1) / 256).std()))
for o in ops: print("  '%s' %.2fx (sd %.2f)" % (chr(o), E[:, o].mean(), E[:, o].std()))
m = E.mean(0); top = np.argsort(-m)[:14]
print('most enriched bytes overall:', [(int(b), chr(b) if 32 < b < 127 else '.', round(float(m[b]), 2)) for b in top])
allp = np.concatenate([np.fromfile(f, dtype=np.uint8) for f in files]).reshape(-1, 64)
prof = np.isin(allp, list(ops)).mean(0)
print('instruction share by position 0..63:', np.round(prof, 2).tolist())
