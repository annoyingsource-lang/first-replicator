# Brute-force check of the nested-square identity behind the mirror lemma, 2D von Neumann, random rules.
import itertools, random
from fractions import Fraction
N=[(1,0),(-1,0),(0,1),(0,-1)]
T=[(1,0),(-1,0),(0,1),(0,-1)]
cells=sorted(set((t[0]+n[0],t[1]+n[1]) for t in T for n in N)|set(T)); idx={c:i for i,c in enumerate(cells)}
random.seed(1)
for trial in range(20):
    f=[[random.randint(0,1) for _ in range(5)] for _ in (0,1)]
    g=lambda c,s:1-2*f[c][s]
    tot=0
    for bits in range(1<<len(cells)):
        p=1
        for t in T:
            s=sum(bits>>idx[(t[0]+n[0],t[1]+n[1])]&1 for n in N); p*=g(bits>>idx[t]&1,s)
        tot+=p
    lhs=Fraction(tot,1<<len(cells))
    gam=lambda a:Fraction(sum(g(c,a+j) for c in (0,1) for j in (0,1)),4)   # centre and one free neighbour averaged
    rhs=Fraction(0)
    for a in (0,1):
        for b in (0,1):
            for b2 in (0,1):
                inner=sum(gam(a+b+c)*gam(a+b2+c) for c in (0,1))/2
                rhs+=inner*inner/8
    assert lhs==rhs,(f,lhs,rhs)
print("identity E[g at the 4 arms] = nested sum of squares: verified for 20 random rules")
