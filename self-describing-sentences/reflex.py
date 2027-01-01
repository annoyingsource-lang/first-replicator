"""Self-describing word lists ("reflexicons", Sallows): a list such as "sixteen e's, five f's, ..." in which
every letter that occurs is listed with its true count. Step 1 proves upper bounds on every count, so that
step 2, an exhaustive search inside those bounds, finds all of them."""
from auto import *
import sys
def name999(n):
    if n<100: return english(n)
    return ONES[n//100]+" hundred"+(" and "+english(n%100) if n%100 else "")
def ln(v): return sum(ch.isalpha() for ch in name999(v))
def cost(v): return v-ln(v)-1-(v>1)      # an item "v x('s)" raises the total count by v and the text by ln+1(+1)
def bounds(nitems,M=99):
    """Total of all counts = total letters in the text, so the costs of the items sum to zero.
    For each letter, the most copies the number names can hold under that rule, by dynamic programming."""
    W=table(M=M);cs=[cost(v) for v in range(1,M+1)];lowest=min(cs)*nitems;off=-lowest;width=2*off+1
    out={}
    for x in range(26):
        if W[:,x].max()==0: continue
        NEG=-10**9;best=np.full((nitems+1,width),NEG);best[0,off]=0   # best[k][sum of costs]
        for k in range(nitems):
            for v in range(1,M+1):
                c=cs[v-1];src=best[k]
                if c>=0: cand=np.full(width,NEG);cand[c:]=src[:width-c] if c else src
                else: cand=np.full(width,NEG);cand[:width+c]=src[-c:]
                best[k+1]=np.maximum(best[k+1],cand+W[v-1,x])
        out[AZ[x]]=1+int(max(best[k,off] for k in range(1,nitems+1)))
    return out
if __name__=="__main__":
    k=int(sys.argv[1]) if len(sys.argv)>1 else 0     # number of dummy items "one #" allowed
    n=16+k
    # no count can reach 100: such an item costs at least min(cost(100..999)); the other items can repay at most:
    big=min(cost(v) for v in range(100,1000));repay=-(n+2-1)*min(cost(v) for v in range(1,100))
    print(f"items at most {n} (+2 if 'hundred and' brought in a, d). cheapest count over 99 costs {big}, the rest can repay at most {repay}:", "no count reaches 100" if big>repay else "BOUND FAILS")
    bd=bounds(n);print("proved upper bounds:",bd)
    A=EN[:5];need=max(v for a,v in bd.items() if a not in A);print("largest bound outside",A,"is",need, "; bounds inside",[bd[a] for a in A])
    BM=int(sys.argv[2]) if len(sys.argv)>2 else need
    W=table();b=k*vec("one")
    nn,tr,s=solve(W,[b],order=EN,LB=11,BM=BM,Z=1,workers=1)
    print("dummies",k,"search limit",BM,"solutions",nn[0],"candidates looked up",tr[0])
    for c in s[0]:
        S=np.vstack([0*W[:1],W])[c].sum(0)+b
        selfonly=[AZ[x] for x in range(26) if c[x]==1 and S[x]==0]
        txt=", ".join(f"{english(v)} {a}"+("'s" if v>1 else "") for a,v in zip(AZ,c) if v)
        full=txt+"".join(", one #" for _ in range(k))
        chk=all(full.replace("#","").count(a)==c[i] for i,a in enumerate(AZ))
        print(("PURE " if not selfonly and k==0 else f"(self-only items: {selfonly}) "),"text check",chk,":",txt)
