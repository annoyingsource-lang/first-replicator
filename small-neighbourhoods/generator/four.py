# Fourier coefficients (scaled by 2^(k+1)) of g=(-1)^f for outer-totalistic f(c,s)
from math import comb
import numpy as np, sys
def kappa(k):
    return np.array([[sum((-1)**i*comb(j,i)*comb(k-j,s-i) for i in range(0,min(j,s)+1) if s-i<=k-j) for s in range(k+1)] for j in range(k+1)],dtype=np.int64)
def all_rules(k):
    n=2*k+2
    R=np.arange(1<<n,dtype=np.int64)
    bits=((R[:,None]>>np.arange(n))&1).astype(np.int64)
    h=1-2*bits
    return R,h[:,:k+1],h[:,k+1:]
def PQ(k):
    R,h0,h1=all_rules(k); K=kappa(k)
    P=(h0+h1)@K.T; Q=(h0-h1)@K.T
    return R,P,Q
if __name__=="__main__":
    k=int(sys.argv[1]); R,P,Q=PQ(k)
    ok=(P[:,0]==0)&(P[:,1]==0)&(P[:,2]==0)&(Q[:,1]==0)
    print(k, ok.sum())
