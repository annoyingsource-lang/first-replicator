"""Round 2: fragility. One extra letter in the opening; where is the nearest true sentence?"""
from auto import *
import sys
rows=[l.rstrip("\n").split("\t") for l in open("results/round1_english.tsv")]
rng=np.random.default_rng(2);W=table()
yes=[r for r in rows if int(r[0])>0];no=[r for r in rows if int(r[0])==0]
P=[yes[i] for i in rng.choice(len(yes),25,replace=False)]+[no[i] for i in rng.choice(len(no),25,replace=False)]
bs=[];
for r in P:
    for x in range(26):
        b=base(r[1]);b[x]+=1;bs.append(b)
n,_,s=solve(W,bs,order=EN,LB=11)
with open("results/round2_neighbours.tsv","w") as f:
    for i,r in enumerate(P):
        for x in range(26):
            k=i*26+x;f.write(f"{r[0]}\t{r[1]}\t{AZ[x]}\t{n[k]}\t"+" | ".join(" ".join(map(str,c)) for c in s[k])+"\n")
print("done")
