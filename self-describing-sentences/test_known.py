"""Known answers: Sallows' published results, and Robinson's digit sentence (exactly two solutions)."""
from auto import *
import time
W=table();T=["This pangram tables but","This autogram contains","This pangram lists","This pangram contains","This pangram tables","This pangram boasts","This pangram containeth","This sentence employs","This sentence contains","This epilogue contains","This angram contains","This twenty-first pangram scored","This pangram comprises","This pangram consists of","This pangram is composed of","This pangram uses","This pangram employs","This pangram has"]
bs=[base(t) for t in T]+[base("This pangram contains",conj="")]
t=time.time();n,nd,s=solve(W,bs,order=EN,LB=11)
for t_,a,b_,c in zip(T+["This pangram contains (&)"],n,nd,s):
    print(f"{t_:34s} solutions {a}  nodes {b_}")
    for x in c: print("     "," ".join(f"{l}{v}" for l,v in zip(AZ,x)))
print("seconds",time.time()-t)
# digits: "In this sentence the number of 0s is _, of 1s is _, ..." each digit named once
D="0123456789";Wd=np.array([vec(str(v),D) for v in range(1,100)])
n,nd,s=solve(Wd,[[1]*10],LB=5);print("Robinson",n,s)
