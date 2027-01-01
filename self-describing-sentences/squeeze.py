"""P12: the squeeze factor 1/det(I-J). J = least-squares slope of S(c) (letters used by the number names)
against c (the counts), over candidates drawn evenly from the range where round 1 found solutions."""
from auto import *
W=table();ACT=[AZ.index(a) for a in EN];S=[]
for l in open("results/round1_english.tsv"):
    f=l.rstrip("\n").split("\t")
    if f[2]: S+=[list(map(int,x.split())) for x in f[2].split(" | ")]
S=np.array(S)
for nm,(lo,hi) in (("full range of solutions",(S.min(0),S.max(0))),("middle 80 percent",(np.percentile(S,10,0).astype(int),np.percentile(S,90,0).astype(int)))):
    for seed in (6,7):
        rng=np.random.default_rng(seed);c=rng.integers(lo,hi+1,(200000,26));Y=W[c-1].sum(1)[:,ACT].astype(float);X=c[:,ACT].astype(float)
        X1=np.c_[X-X.mean(0),np.ones(len(X))];J=np.linalg.lstsq(X1,Y,rcond=None)[0][:-1].T
        print(nm,"seed",seed,"trace J",round(np.trace(J),3),"squeeze factor",round(1/abs(np.linalg.det(np.eye(16)-J)),3))
