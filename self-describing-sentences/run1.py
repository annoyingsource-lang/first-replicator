"""Round 1: how many solutions do natural English openings have?"""
from auto import *
import itertools, collections, sys
NOUN="sentence pangram autogram text line phrase statement paragraph list inventory message note tally remark example specimen passage string page record".split()
DET=["This","This little","This first","This short","Our","My","The present","This very","Here is a","This honest"]
VERB=["contains","has","lists","uses","employs","holds","comprises","consists of","is composed of","boasts","includes","displays","is made of","shows","carries","features","possesses","is built from","spells","needs"]
ALL=[" ".join(p) for p in itertools.product(DET,NOUN,VERB)]
def main():
    rng=np.random.default_rng(1);pick=rng.choice(len(ALL),800,replace=False)
    T=[ALL[i] for i in pick];n,_,s=solve(table(),[base(t) for t in T],order=EN,LB=11)
    with open("results/round1_english.tsv","w") as f:
        for t,k,S in zip(T,n,s): f.write(f"{k}\t{t}\t"+" | ".join(" ".join(map(str,x)) for x in S)+"\n")
    print("openings",len(n),"mean",n.mean(),"+-",n.std()/len(n)**.5,"var/mean",n.var()/n.mean(),"at least one",(n>0).mean())
    print(sorted(collections.Counter(n.tolist()).items()))
    allc=np.array([x for S in s for x in S]);print("largest counts",dict(zip(AZ,allc.max(0))))
if __name__=="__main__": main()
