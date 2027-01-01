"""Round 3: the mean number of solutions without solving (P8), and the corner effect (P9)."""
from auto import *
import sys,time
W=table();rows=[l.rstrip("\n").split("\t") for l in open("results/round1_english.tsv")]
B=np.array([base(r[1]) for r in rows]);n1=np.array([int(r[0]) for r in rows])
lo,hi=B.min(0),B.max(0);act=np.where(W.sum(0)>0)[0];ina=np.where(W.sum(0)==0)[0]
rare=[AZ.index(a) for a in "glwxyuvfhr"]
# P9
r=B[:,rare].sum(1);o=np.argsort(r);k=len(o)//3
print("P9 thirds by rare letters in opening: mean solutions",[round(n1[o[i*k:(i+1)*k]].mean(),3) for i in range(3)],"rare-letter sums",[int(r[o[i*k]]) for i in range(3)],"corr",np.corrcoef(r,n1)[0,1])
# P8 sampling estimate. Candidate c: inactive letters uniform in the box (they equal the opening's), active
# letters uniform in a range R wide enough to hold every c that can land in the box (checked: no hits at R's edges).
cap=np.where(np.isin(np.arange(26),np.argsort(-W[:39].sum(0),kind="stable")[:6]),99,16)
Rlo=lo.copy();Rhi=np.minimum(cap,hi+np.array([30 if cap[x]==99 else 12 for x in range(26)]))
rng=np.random.default_rng(3);hits=0;N=0;edge=0;t=time.time()
vol=np.prod((Rhi-Rlo+1)[act].astype(float))/np.prod((hi-lo+1)[act].astype(float))
per=[]
for it in range(int(sys.argv[1]) if len(sys.argv)>1 else 30):
    m=1_000_000;c=np.empty((m,26),np.int16)
    for x in ina:c[:,x]=rng.integers(lo[x],hi[x]+1,m)
    for x in act:c[:,x]=rng.integers(Rlo[x],Rhi[x]+1,m)
    S=np.zeros((m,26),np.int16)
    for y in range(26):S+=W[c[:,y]-1].astype(np.int16)
    b=c-S;ok=((b>=lo)&(b<=hi))[:,act].all(1)
    hits+=ok.sum();N+=m;per.append(ok.sum());edge+=(c[ok][:,act]==Rhi[act]).any(1).sum()
per=np.array(per)
if N: est=vol*hits/N
if N: print(f"P8 sampling: hits {hits} of {N}, hits at the upper edge of the candidate range (excluding capped letters matters) {edge}; mean solutions {est:.3f} +- {vol*per.std()/1e6/len(per)**.5:.3f}; {time.time()-t:.0f}s")
if len(sys.argv)>2:
    rng=np.random.default_rng(4);bs=rng.integers(lo,hi+1,(int(sys.argv[2]),26));n,_,s=solve(W,bs,order=EN,LB=11)
    np.savetxt("results/round3_uniform_box.tsv",np.c_[n,bs],fmt="%d",delimiter="\t")
    print(f"P8 solver on {len(n)} uniform openings: mean {n.mean():.3f} +- {n.std()/len(n)**.5:.3f}, at least one {np.mean(n>0):.3f}")
