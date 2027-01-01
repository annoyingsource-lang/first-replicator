import itertools, sys, numpy as np
from math import comb
from four import PQ
from twin import find_twins, show
_cache={}
def survivors(N):
    k=len(N); d=len(N[0]); Ns=set(N)
    if k not in _cache: _cache[k]=PQ(k)
    R,P,Q=_cache[k]
    P=P.astype(object) if k>12 else P; 
    ok=(P[:,0]==0)
    diffs=set(tuple(a-b for a,b in zip(n,m)) for n in N for m in N)-{tuple([0]*d)}
    ms_out=set(); ms_in=set()
    for t in diffs|Ns:
        m=sum(tuple(a+b for a,b in zip(n,t)) in Ns for n in N)
        (ms_in if t in Ns else ms_out).add(m)
    for m in ms_out:
        ok&=(sum(comb(m,j)*P[:,j]**2 for j in range(m+1))==0)
    for m in ms_in:
        ok&=(sum(comb(m,j)*(P[:,j]**2+2*P[:,j+1]*Q[:,j]+Q[:,j+1]**2) for j in range(m+1))==0)
    return R[ok]
def table(r,k): return [[(int(r)>>(c*(k+1)+s))&1 for s in range(k+1)] for c in (0,1)]
def six(k):
    fs=[lambda c,s:c,lambda c,s:1-c,lambda c,s:s%2,lambda c,s:(s+1)%2,lambda c,s:(s+c)%2,lambda c,s:(s+c+1)%2]
    return {sum(f(c,s)<<(c*(k+1)+s) for c in (0,1) for s in range(k+1)) for f in fs}
def boxes(d,maxcells):
    out=[b for b in itertools.product(range(1,maxcells+1),repeat=d) if np.prod(b)<=maxcells and np.prod(b)>=1]
    return sorted(out,key=lambda b:(np.prod(b),max(b)))
def analyse(N,maxcells=8,verbose=False):
    k=len(N); S=survivors(N); s6=six(k); left=[]
    for r in S:
        if int(r) in s6: continue
        f=table(r,k); found=None
        for b in boxes(len(N[0]),maxcells):
            res=find_twins(N,f,b)
            if res: found=b; break
        if verbose: print(f,found)
        if not found: left.append(f)
    return len(S),left
if __name__=="__main__":
    sets=[]
    for mx in range(2,8):
        for comb_ in itertools.chain.from_iterable(itertools.combinations(range(1,mx),r) for r in range(1,4)):
            pos=list(comb_)+[mx]
            from math import gcd
            from functools import reduce
            if reduce(gcd,pos)!=1 or len(pos)>4: continue
            sets.append(pos)
    for pos in sets:
        N=[(p,) for p in pos]+[(-p,) for p in pos]
        n,left=analyse(N,maxcells=7)
        print(pos,"pair-identity survivors:",n,"unkilled:",left,flush=True)
