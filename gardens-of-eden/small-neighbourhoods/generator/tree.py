"""Finite reduction: every symmetric neighbourhood with 2m cells is the image of the von Neumann
neighbourhood V_m under a homomorphism Z^m -> Z^d.  Nodes = (saturated) kernels, explored by rank.
At each node: explicit twin certificates for every rule that passes the universal filter.
A neighbourhood not in the tree inherits all certificates of its deepest ancestor in the tree."""
import itertools, sys, json, time
from math import gcd
import numpy as np
from four import PQ
from twin import find_twins
from explore import six, table

m=int(sys.argv[1]); k=2*m
# ---------- universal filter (valid for every symmetric N with k>=4) ----------
R,P,Q=PQ(k)
ok=(P[:,0]==0)&(P[:,1]==0)&(P[:,2]==0)
classB=(P==0).all(axis=1); ok&=~(classB&(Q[:,1]!=0))
CAND=[int(r) for r in R[ok] if int(r) not in six(k)]
print("rules passing the universal filter (beyond the six):",len(CAND),flush=True)

# ---------- integer lattice helpers ----------
def hnf(M):
    """row Hermite normal form (unique under left unimodular action) of an integer matrix with full row rank"""
    A=[list(r) for r in M]; nr=len(A); nc=len(A[0]); r=0; piv=[]
    for c in range(nc):
        if r==nr: break
        while True:
            nz=[i for i in range(r,nr) if A[i][c]!=0]
            if not nz: break
            i=min(nz,key=lambda i:abs(A[i][c])); A[r],A[i]=A[i],A[r]
            done=True
            for i in range(r+1,nr):
                q=A[i][c]//A[r][c]
                if q: A[i]=[a-q*b for a,b in zip(A[i],A[r])]
                if A[i][c]!=0: done=False
            if done: break
        if A[r][c]!=0:
            if A[r][c]<0: A[r]=[-a for a in A[r]]
            for i in range(r):
                q=A[i][c]//A[r][c]
                if q: A[i]=[a-q*b for a,b in zip(A[i],A[r])]
            piv.append(c); r+=1
    return tuple(tuple(x) for x in A)
SIGNPERMS=[(p,s) for p in itertools.permutations(range(m)) for s in itertools.product((1,-1),repeat=m)]
def key(Pm):
    best=None
    for p,s in SIGNPERMS:
        M=[[row[p[j]]*s[j] for j in range(m)] for row in Pm]
        h=hnf(M)
        if best is None or h<best: best=h
    return best
def quotient_map(w):
    """unimodular U (d x d) with U w = (g,0,...,0); returns rows 1.. of U (the map Z^d -> Z^(d-1) with kernel Zw for primitive w)"""
    d=len(w); U=[[int(i==j) for j in range(d)] for i in range(d)]; v=list(w)
    for i in range(d-1,0,-1):
        while v[i]!=0:
            q=v[i-1]//v[i]
            v[i-1]-=q*v[i]; U[i-1]=[a-q*b for a,b in zip(U[i-1],U[i])]
            v[i-1],v[i]=v[i],v[i-1]; U[i-1],U[i]=U[i],U[i-1]
    assert abs(v[0])==1 and not any(v[1:])
    return U[1:]
def apply(U,c): return tuple(sum(a*b for a,b in zip(row,c)) for row in U)
def cols(Pm): return [tuple(row[j] for row in Pm) for j in range(m)]
def valid(Pm):
    cs=cols(Pm); allv=cs+[tuple(-a for a in c) for c in cs]
    return len(set(allv))==2*m and all(any(c) for c in cs)

add=lambda a,b: tuple(p+q for p,q in zip(a,b))
def equalities(N,x,y,D):
    need=set()
    for w in set(add(c,n) for c in D for n in N)|set(D):
        e=[(w in p)*(k+1)+sum(add(w,n) in p for n in N) for p in (x,y)]
        if e[0]!=e[1]: need.add((min(e),max(e)))
    return need
def kills(eq,r): return all((r>>a&1)==(r>>b&1) for a,b in eq)
def cert_cells(N,D):
    W=set(add(c,n) for c in D for n in N)|set(D)
    return W|set(add(c,n) for c in W for n in N)
def shapes(N):
    d=len(N[0]); z=tuple([0]*d); out=[]
    pos=N[:m]
    out+= [frozenset([z,n]) for n in pos]
    out+= [frozenset([z])]
    out+= [frozenset([z,n,add(n,n2)]) for n in pos for n2 in N if add(n,n2)!=z]
    out+= [frozenset([z,n,n2,add(n,n2)]) for n in pos for n2 in pos if n<n2]
    out+= [frozenset([z]+N)]
    out+= [frozenset([z]+N+[add(a,b) for a in N for b in N])]
    seen=[];
    for s in out:
        if s not in seen: seen.append(s)
    return seen

def solve_node(Pm,inherited):
    N=cols(Pm); N=N+[tuple(-a for a in c) for c in N]
    certs=[]; todo=set(CAND)
    for (x,y,D) in inherited:
        eq=equalities(N,x,y,D)
        hit={r for r in todo if kills(eq,r)}
        if hit: certs.append((x,y,D)); todo-=hit
    sh=shapes(N); fail=[]
    while todo:
        r=min(todo); f=table(r,k); res=None
        for Dset in sh:
            res=find_twins(N,f,Dset)
            if res: break
        if not res: fail.append(r); todo.discard(r); continue
        xd,yd,D=res; x={c for c in xd if xd[c]}; y={c for c in yd if yd[c]}
        eq=equalities(N,x,y,D); assert kills(eq,r)
        certs.append((x,y,set(D))); todo-={q for q in todo if kills(eq,q)}
    return N,certs,fail

root=[[int(i==j) for j in range(m)] for i in range(m)]
queue=[(root,[])]; seen={key(root)}; nodes=[]; t0=time.time(); allfail=[]
while queue:
    Pm,inh=queue.pop(); d=len(Pm)
    N,certs,fail=solve_node(Pm,inh)
    if fail: allfail.append((Pm,fail)); print("UNRESOLVED at",cols(Pm),[table(r,k) for r in fail],flush=True)
    nodes.append({"P":Pm,"certs":[{"x":sorted(x),"y":sorted(y),"D":sorted(D)} for x,y,D in certs]})
    nchild=0
    if d>1:
        ws=set()
        for x,y,D in certs:
            C=sorted(cert_cells(N,D))
            for a,b in itertools.combinations(C,2):
                w=[p-q for p,q in zip(a,b)]; g=0
                for t in w: g=gcd(g,t)
                w=[t//g for t in w]
                if next(t for t in w if t)<0: w=[-t for t in w]
                ws.add(tuple(w))
        for w in ws:
            U=quotient_map(w); P2=[[sum(U[i][l]*Pm[l][j] for l in range(d)) for j in range(m)] for i in range(d-1)]
            if not valid(P2): continue
            kk=key(P2)
            if kk in seen: continue
            seen.add(kk); nchild+=1
            inh2=[]
            for x,y,D in certs:
                C=cert_cells(N,D); img={apply(U,c) for c in C}
                if len(img)==len(C): inh2.append(({apply(U,c) for c in x},{apply(U,c) for c in y},{apply(U,c) for c in D}))
            queue.append((P2,inh2))
    if len(nodes)%50==1 or d>=m-1: print("node",len(nodes),"dim",d,"N+=",cols(Pm),"certs",len(certs),"new children",nchild,"queue",len(queue),"t=%.0fs"%(time.time()-t0),flush=True)
json.dump({"m":m,"candidates":CAND,"nodes":nodes},open("tree_m%d.json"%m,"w"))
print("DONE nodes:",len(nodes),"unresolved nodes:",len(allfail),"max 1D radius:",max((max(abs(c[0]) for c in cols(n["P"])) for n in nodes if len(n["P"])==1),default=0))
