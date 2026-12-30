# make a random soup with one hand-written replicator at program 0 (paper's palindrome form)
import sys, os
logN=int(sys.argv[1]); out=sys.argv[2]; seed=int(sys.argv[3])
import random; r=random.Random(seed)
N=1<<logN
d=bytearray(r.getrandbits(8) for _ in range(N*64))
rep=b"[[{.>]-]"+b" "*48+b"]-]>.{[["
d[:64]=rep
open(out,'wb').write(d)
