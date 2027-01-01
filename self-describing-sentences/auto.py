"""Shared helpers: number names to letter vectors, calling the solver."""
import subprocess, string, unicodedata, os
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); AZ=string.ascii_lowercase
def vec(s,alpha=AZ): return np.array([s.lower().count(a) for a in alpha])
ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="x x twenty thirty forty fifty sixty seventy eighty ninety".split()
def english(n): return ONES[n] if n<20 else TENS[n//10]+("-"+ONES[n%10] if n%10 else "")
def table(name=english,M=99,alpha=AZ,plural="s"):
    return np.array([vec(name(v)+(plural if v>1 else ""),alpha) for v in range(1,M+1)])
EN="estnoirhyfvwgxul"  # English: with LB=11 the five commonest number-name letters are searched up to 99, the other eleven up to BM
def solve(W,bs,LB=None,workers=4,order=None,BM=22,Z=0):
    if isinstance(order,str): order=[AZ.index(a) for a in order]
    """All solutions for each opening vector. Letters no number name uses have fixed counts and are folded
    into the base. Returns (number of solutions, work done, list of full count vectors)."""
    exe=HERE+"/solve"
    if not os.path.exists(exe) or os.path.getmtime(exe)<os.path.getmtime(HERE+"/solve.c"):
        subprocess.check_call(["gcc","-O3","-march=native","-o",exe,HERE+"/solve.c"])
    bs=np.asarray(bs); use=W.sum(0); act=[x for x in np.argsort(-W.sum(0),kind="stable") if use[x]>0] if order is None else order
    fix=[x for x in range(W.shape[1]) if use[x]==0]
    b2=bs.copy()
    if not Z:
        for x in fix: b2+=W[bs[:,x]-1]
    if LB is None: LB=min(10,max(len(act)-6,len(act)//2))
    LA=len(act)-LB
    inp=f"{LA} {LB} {W.shape[0]}\n"+"\n".join(" ".join(map(str,r)) for r in W[:,act])+f"\n{len(bs)}\n"+"\n".join(" ".join(map(str,r)) for r in b2[:,act])+"\n"
    out=subprocess.run([exe,str(workers),str(BM),str(Z)],input=inp,capture_output=True,text=True,check=True).stdout.splitlines()
    n=[];tr=[];sols=[]
    for l,b0 in zip(out,bs):
        f=l.split("|");a=f[0].split();n.append(int(a[0]));tr.append(int(a[1]));S=[]
        for s in f[1:]:
            c=b0.copy()*(1-Z);c[act]=np.array(s.split(),int);WW=np.vstack([0*W[:1],W])
            assert (b0+(c>0)*Z+WW[c].sum(0)==c).all();S.append(c)
        sols.append(S)
    return np.array(n),np.array(tr),sols
def base(opening,conj="and",alpha=AZ): return vec(opening+conj,alpha)+1  # +1: each letter is itself named once
