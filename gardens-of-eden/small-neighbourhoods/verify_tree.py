#!/usr/bin/env python3
"""Independent check of the finite reduction (standard library only).

Usage: python3 verify_tree.py tree_m2.json      (m = 2, 3, ...; neighbourhoods with k = 2m cells)

Claim checked: for EVERY symmetric neighbourhood N = -N with 2m cells in Z^d (any d), the only
two-state outer-totalistic rules f(c,s) without a Garden of Eden are c, c+1, s, s+1, s+c, s+c+1 (mod 2).

What the script verifies:
 (A) Every rule other than the six either fails the universal filter (a proved necessary condition,
     recomputed here from scratch) or is in the candidate list.
 (B) At every node (a neighbourhood N = columns of P and their negatives) every candidate rule has a
     pair of different finite patterns x, y with the same image ("twins"), so it has a Garden of Eden.
 (C) Closure: a neighbourhood that is NOT a node is a quotient of a node under which every certificate
     of that node stays injective on the cells it uses, so the certificates carry over unchanged.
     Concretely: for every node and every direction w that identifies two cells used by one of its
     certificates, the quotient by w is either not a neighbourhood with 2m cells or is again a node.
"""
import json, sys, itertools
from math import gcd, comb
import gzip
T=json.load((gzip.open if sys.argv[1].endswith(".gz") else open)(sys.argv[1], "rt"))  # plain or gzipped tree
m=T["m"]; k=2*m; nodes=T["nodes"]; CAND=T["candidates"]
bit=lambda r,c,s:(r>>(c*(k+1)+s))&1          # rule r as a truth table f(c,s)
SIX=set()
for a,b,cst in [(1,0,0),(1,0,1),(0,1,0),(0,1,1),(1,1,0),(1,1,1)]:
    SIX.add(sum(((a*c+b*s+cst)&1)<<(c*(k+1)+s) for c in (0,1) for s in range(k+1)))
# ---- (A) universal filter, recomputed.  g=(-1)^f.  P_j = E[g * chi_S], |S|=j neighbours, centre not in S;
#      Q_j likewise with the centre in S.  Proved necessary for surjectivity: P_0=P_1=P_2=0, and if all P_j=0 then Q_1=0.
def kraw(j,s): return sum((-1)**i*comb(s,i)*comb(k-s,j-i) for i in range(j+1))   # sum over S of chi_S on a state with s ones
def coeff(r,j,centre):
    return sum((-1)**bit(r,c,s)*comb(k,s)*kraw(j,s)*((-1)**c if centre else 1) for c in (0,1) for s in range(k+1))
# enumerate efficiently: P_0=P_1=P_2=0 are three linear conditions on the +-1 vector; do it by splitting on c
from collections import defaultdict
half=defaultdict(list)
w=[[comb(k,s)*kraw(j,s) for s in range(k+1)] for j in range(k+1)]
for h in range(1<<(k+1)):
    sg=[1-2*((h>>s)&1) for s in range(k+1)]
    half[tuple(sum(w[j][s]*sg[s] for s in range(k+1)) for j in (0,1,2))].append(h)
passing=set()
for key3,L in half.items():
    for h1 in half.get(tuple(-a for a in key3),[]):
        for h0 in L:
            r=h0|(h1<<(k+1))
            if all(coeff(r,j,0)==0 for j in range(k+1)) and coeff(r,1,1)!=0: continue   # class B with Q_1 != 0
            passing.add(r)
assert SIX<=passing
assert passing-SIX==set(CAND), "candidate list does not match the universal filter"
print("(A) ok: %d of %d rules pass the universal filter; %d candidates beyond the six"%(len(passing),1<<(2*k+2),len(CAND)))
# ---- lattice helpers
def hnf(M):
    A=[list(r) for r in M]; nr=len(A); nc=len(A[0]); r=0
    for c in range(nc):
        if r==nr: break
        while True:
            nz=[i for i in range(r,nr) if A[i][c]]
            if not nz: break
            i=min(nz,key=lambda i:abs(A[i][c])); A[r],A[i]=A[i],A[r]
            for i in range(r+1,nr):
                q=A[i][c]//A[r][c]; A[i]=[a-q*b for a,b in zip(A[i],A[r])]
            if not any(A[i][c] for i in range(r+1,nr)): break
        if A[r][c]:
            if A[r][c]<0: A[r]=[-a for a in A[r]]
            for i in range(r):
                q=A[i][c]//A[r][c]; A[i]=[a-q*b for a,b in zip(A[i],A[r])]
            r+=1
    assert r==nr
    return tuple(map(tuple,A))
SP=[(p,s) for p in itertools.permutations(range(m)) for s in itertools.product((1,-1),repeat=m)]
def key(P): return min(hnf([[row[p[j]]*s[j] for j in range(m)] for row in P]) for p,s in SP)
def quotient(w):
    d=len(w); U=[[int(i==j) for j in range(d)] for i in range(d)]; v=list(w)
    for i in range(d-1,0,-1):
        while v[i]:
            q=v[i-1]//v[i]; v[i-1]-=q*v[i]; U[i-1]=[a-q*b for a,b in zip(U[i-1],U[i])]
            v[i-1],v[i]=v[i],v[i-1]; U[i-1],U[i]=U[i],U[i-1]
    assert abs(v[0])==1 and not any(v[1:])
    for row in U[1:]: assert sum(a*b for a,b in zip(row,w))==0
    return U[1:]
def neigh(P):
    cs=[tuple(row[j] for row in P) for j in range(m)]
    return cs+[tuple(-a for a in c) for c in cs]
add=lambda a,b:tuple(p+q for p,q in zip(a,b))
keys={key(n["P"]) for n in nodes}
assert key([[int(i==j) for j in range(m)] for i in range(m)]) in keys, "root missing"
ncert=0; nclos=0
for n in nodes:
    P=n["P"]; d=len(P); N=neigh(P)
    assert len(set(N))==k and all(any(c) for c in N)
    left=set(CAND); used=set()
    for ct in n["certs"]:
        x=set(map(tuple,ct["x"])); y=set(map(tuple,ct["y"])); D=set(map(tuple,ct["D"]))
        W=D|{add(c,nb) for c in D for nb in N}                       # every cell whose image can differ
        R=W|{add(c,nb) for c in W for nb in N}                       # every cell the certificate uses
        assert x!=y and (x^y)<=D and x<=R and y<=R                   # x, y: sets of live cells, all else dead
        eq=set()
        for c in W:
            e=[(c in p,sum(add(c,nb) in p for nb in N)) for p in (x,y)]
            if e[0]!=e[1]: eq.add((e[0],e[1]))
        left-={r for r in left if all(bit(r,int(a[0]),a[1])==bit(r,int(b[0]),b[1]) for a,b in eq)}
        if d>1: used|={(a,b) for a in R for b in R if a<b}
        ncert+=1
    assert not left, ("candidate without twins at",N[:m])
    # ---- (C) closure
    dirs=set()
    for a,b in used:
        v=[p-q for p,q in zip(a,b)]; g=0
        for t in v: g=gcd(g,t)
        dirs.add(tuple(t//g for t in v))
    for wv in dirs:
        U=quotient(list(wv)); P2=[[sum(U[i][l]*P[l][j] for l in range(d)) for j in range(m)] for i in range(d-1)]
        N2=neigh(P2)
        if len(set(N2))<k or not all(any(c) for c in N2): continue
        assert key(P2) in keys, ("quotient is not a node",N[:m],wv)
        nclos+=1
print("(B) ok: %d nodes, %d certificates, every candidate has twins at every node"%(len(nodes),ncert))
print("(C) ok: %d quotient checks, all land on nodes"%nclos)
print("VERIFIED for m = %d: every symmetric neighbourhood with %d cells has exactly the six rules"%(m,k))
