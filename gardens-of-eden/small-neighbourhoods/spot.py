"""End-to-end spot check of the reduction: random neighbourhoods N with 2m cells in Z or Z^2, far outside
the tree.  For each, try the certificate sets of ALL nodes whose neighbourhood maps onto N (by brute force
over signed permutations of the generators) -- here simply: push every node's certificates forward when a
homomorphism node-lattice -> Z^d exists, and test directly whether some node's certificates kill all candidates."""
import json, sys, random, itertools
from fractions import Fraction
m=int(sys.argv[1]); k=2*m; F="tree_m%d.json"%m
import gzip, os
T=json.load(open(F) if os.path.exists(F) else gzip.open(F+".gz","rt"))  # the 8-cell tree is stored gzipped
CAND=T["candidates"]
bit=lambda r,c,s:(r>>(c*(k+1)+s))&1
add=lambda a,b:tuple(p+q for p,q in zip(a,b))
def solve_hom(P,target):
    """integer matrix A (dd x d) with A*P[:,j] = target[j] for all j, or None.  P is d x m of rank d."""
    d=len(P); dd=len(target[0])
    # pick d independent columns
    for colsel in itertools.combinations(range(m),d):
        M=[[Fraction(P[i][j]) for j in colsel] for i in range(d)]
        # invert M
        n=d; A=[row[:]+[Fraction(int(i==j)) for j in range(n)] for i,row in enumerate(M)]
        okk=True
        for c in range(n):
            p=next((r for r in range(c,n) if A[r][c]!=0),None)
            if p is None: okk=False;break
            A[c],A[p]=A[p],A[c]; pv=A[c][c]; A[c]=[a/pv for a in A[c]]
            for r in range(n):
                if r!=c and A[r][c]!=0: fct=A[r][c]; A[r]=[a-fct*b for a,b in zip(A[r],A[c])]
        if not okk: continue
        Minv=[row[n:] for row in A]
        H=[[sum(Fraction(target[colsel[l]][i])*Minv[l][j] for l in range(d)) for j in range(d)] for i in range(dd)]
        if any(h.denominator!=1 for row in H for h in row): return None
        H=[[int(h) for h in row] for row in H]
        if all(tuple(sum(H[i][l]*P[l][j] for l in range(d)) for i in range(dd))==tuple(target[j]) for j in range(m)): return H
        return None
    return None
def killed_by(node,target):
    P=node["P"]; best=None
    for p in itertools.permutations(range(m)):
        for s in itertools.product((1,-1),repeat=m):
            tg=[tuple(s[j]*a for a in target[p[j]]) for j in range(m)]
            H=solve_hom(P,tg)
            if H is None: continue
            ap=lambda c:tuple(sum(a*b for a,b in zip(row,c)) for row in H)
            N=tg+[tuple(-a for a in t) for t in tg]
            N0=[tuple(row[j] for row in P) for j in range(m)]; N0+= [tuple(-a for a in c) for c in N0]
            left=set(CAND)
            for ct in node["certs"]:
                D=set(map(tuple,ct["D"])); W=D|{add(c,n) for c in D for n in N0}; R=W|{add(c,n) for c in W for n in N0}
                if len({ap(c) for c in R})<len(R): continue          # not injective: certificate does not transfer
                x={ap(tuple(c)) for c in ct["x"]}; y={ap(tuple(c)) for c in ct["y"]}; D2={ap(c) for c in D}
                W2=D2|{add(c,n) for c in D2 for n in N}; eq=set()
                for c in W2:
                    e=[(c in q,sum(add(c,n) in q for n in N)) for q in (x,y)]
                    if e[0]!=e[1]: eq.add((e[0],e[1]))
                left-={r for r in left if all(bit(r,int(a[0]),a[1])==bit(r,int(b[0]),b[1]) for a,b in eq)}
            if not left: return True
    return False
random.seed(int(sys.argv[2])); bad=0; n=0
for trial in range(int(sys.argv[3])):
    dd=random.choice((1,1,2)); B=random.choice((6,12,40))
    tg=[tuple(random.randint(-B,B) for _ in range(dd)) for _ in range(m)]
    N=tg+[tuple(-a for a in t) for t in tg]
    if len(set(N))<k or any(not any(t) for t in tg): continue
    n+=1
    if not any(killed_by(nd,tg) for nd in T["nodes"]): bad+=1; print("NOT COVERED",tg)
print("random neighbourhoods tested:",n,"not covered:",bad)
