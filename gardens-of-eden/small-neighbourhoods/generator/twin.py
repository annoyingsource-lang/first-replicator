"""Search for 'twins': two configurations differing in finitely many cells with the same image.
Rule: table f[c][s].  N: list of offset tuples (symmetric or not)."""
import itertools, sys
from pysat.solvers import Cadical153

class Enc:
    def __init__(s): s.n=0; s.cl=[]
    def new(s): s.n+=1; return s.n
    def add(s,c): s.cl.append(c)
    def totalizer(s, lits):
        # returns unary list o[0..len-1], o[j] <-> at least j+1 of lits true (both directions)
        if len(lits)==1: return list(lits)
        h=len(lits)//2; a=s.totalizer(lits[:h]); b=s.totalizer(lits[h:])
        o=[s.new() for _ in lits]
        A=len(a); B=len(b)
        for i in range(A+1):
            for j in range(B+1):
                # i of a and j of b true -> >= i+j
                if i+j>=1:
                    c=[o[i+j-1]]
                    if i: c.append(-a[i-1])
                    if j: c.append(-b[j-1])
                    s.add(c)
                # not(a>=i+1) and not(b>=j+1) -> not (>= i+j+1)
                if i+j<A+B:
                    c=[-o[i+j]]
                    if i<A: c.append(a[i])
                    if j<B: c.append(b[j])
                    s.add(c)
        return o

def find_twins(N, f, Dbox, extra=None, timeout=None, single_bg=None):
    """Dbox: tuple of side lengths of the box in which x,y may differ. Returns (x,y) dicts on region or None."""
    d=len(N[0]); k=len(N)
    N0=[tuple([0]*d)]+list(N)
    D=set(Dbox) if isinstance(Dbox,(set,frozenset)) else set(itertools.product(*[range(L) for L in Dbox]))
    add=lambda a,b: tuple(p+q for p,q in zip(a,b))
    W=set(add(c,n) for c in D for n in N0)      # cells whose output may differ
    R=set(add(c,n) for c in W for n in N0)      # cells read
    e=Enc()
    X={c:e.new() for c in R}
    Y={c:(e.new() if c in D else X[c]) for c in R}
    dif=[]
    for c in D:
        v=e.new(); dif.append(v)
        e.add([-v,X[c],Y[c]]); e.add([-v,-X[c],-Y[c]])
    e.add(dif)
    for w in W:
        outs=[]
        for V in (X,Y):
            o=e.totalizer([V[add(w,n)] for n in N])
            z=e.new(); outs.append(z)
            for c in (0,1):
                for j in range(k+1):
                    cl=[V[w] if c==0 else -V[w]]
                    if j>=1: cl.append(-o[j-1])
                    if j<k: cl.append(o[j])
                    cl.append(z if f[c][j] else -z)
                    e.add(cl)
        e.add([-outs[0],outs[1]]); e.add([outs[0],-outs[1]])
    s=Cadical153(bootstrap_with=e.cl)
    if not s.solve(): return None
    m=set(l for l in s.get_model() if l>0)
    x={c:int(X[c] in m) for c in R}; y={c:int(Y[c] in m) for c in R}
    return x,y,D

def classB(u): return [list(u),[1-a for a in u]]
def show(x,y,D):
    cells=sorted(x); d=len(cells[0])
    if d==1:
        lo=min(c[0] for c in cells); hi=max(c[0] for c in cells)
        print(''.join(str(x[(i,)]) for i in range(lo,hi+1)))
        print(''.join(str(y[(i,)]) for i in range(lo,hi+1)))
        print(''.join('^' if x[(i,)]!=y[(i,)] else ' ' for i in range(lo,hi+1)))
    elif d==2:
        xs=sorted(set(c[0] for c in cells)); ys=sorted(set(c[1] for c in cells))
        for a in xs:
            print(''.join(('.' if (a,b) not in x else str(x[(a,b)])) for b in ys),'  ',''.join(('.' if (a,b) not in x else ('*' if x[(a,b)]!=y[(a,b)] else str(x[(a,b)]))) for b in ys))
if __name__=="__main__":
    VN=[(1,0),(-1,0),(0,1),(0,-1)]
    for u in ([0,1,1,1,0],[0,0,1,0,0]):
        for box in [(1,2),(2,2),(1,3),(2,3),(3,3)]:
            r=find_twins(VN,classB(u),box)
            if r: print(u,box); show(*r); break
        else: print(u,"none")
