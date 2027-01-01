"""Round 2 analysis: does a true sentence survive one extra letter in its opening?"""
from auto import *
import collections
ACT=[AZ.index(a) for a in EN]
def sols(f): return [np.array(x.split(),int) for x in f.split(" | ")] if f else []
R1={};
for l in open("results/round1_english.tsv"):
    k,t,s=l.rstrip("\n").split("\t");R1[t]=sols(s)
rows=[l.rstrip("\n").split("\t") for l in open("results/round2_neighbours.tsv")]
n=np.array([int(r[3]) for r in rows]);par=np.array([int(r[0])>0 for r in rows])
for nm,m in (("parent has a true sentence",par),("parent has none",~par)):
    x=n[m];print(f"{nm}: {m.sum()} neighbours, mean {x.mean():.3f} +- {x.std()/m.sum()**.5:.3f}, at least one {np.mean(x>0):.3f}")
# by parent: correlation between parent count and mean neighbour count
pc=collections.defaultdict(list)
for r in rows: pc[r[1]].append(int(r[3]))
a=np.array([len(R1[t]) for t in pc]);b=np.array([np.mean(v) for v in pc.values()])
print("per-parent correlation (parent count vs mean neighbour count):",round(np.corrcoef(a,b)[0,1],3),"over",len(a),"parents")
# distance: letters (of the 16 that occur in number names) whose count differs, nearest pair
def dist(S,T): return min(int((s[ACT]!=t[ACT]).sum()) for s in S for t in T)
def l1(S,T): return min(int(abs(s[ACT]-t[ACT]).sum()) for s in S for t in T)
near=[];nl=[]
for r in rows:
    if int(r[0])>0 and int(r[3])>0: near.append(dist(R1[r[1]],sols(r[4])));nl.append(l1(R1[r[1]],sols(r[4])))
# control: same comparison between unrelated openings, matched in how many solutions each side has
rng=np.random.default_rng(5);have=[t for t in R1 if R1[t]];ctl=[];cl=[]
pool=[sols(r[4]) for r in rows if int(r[3])>0]
for r in rows:
    if int(r[0])>0 and int(r[3])>0:
        for _ in range(5):
            t=have[rng.integers(len(have))]
            if t==r[1]: continue
            ctl.append(dist(R1[t],sols(r[4])));cl.append(l1(R1[t],sols(r[4])))
near=np.array(near);ctl=np.array(ctl)
print(f"letters changed, neighbour vs parent: median {np.median(near)}, mean {near.mean():.2f}, min {near.min()}, n {len(near)}")
print(f"letters changed, neighbour vs unrelated opening: median {np.median(ctl)}, mean {ctl.mean():.2f}, min {ctl.min()}, n {len(ctl)}")
print(f"total count change: neighbour {np.mean(nl):.1f}, unrelated {np.mean(cl):.1f}")
print("histogram neighbour:",sorted(collections.Counter(near.tolist()).items()))
print("histogram unrelated:",sorted(collections.Counter(ctl.tolist()).items()))
# which added letter: inactive letters (a b c d j k m p q z) only change one number word
ina=[a for a in AZ if a not in EN]
for nm,sel in (("added letter not used by number names",True),("added letter used by number names",False)):
    d=[dist(R1[r[1]],sols(r[4])) for r in rows if int(r[0])>0 and int(r[3])>0 and ((r[2] in ina)==sel)]
    print(nm,"mean letters changed",round(float(np.mean(d)),2),"n",len(d))
