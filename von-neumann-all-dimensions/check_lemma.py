"""Exhaustive check, for dimensions m = 1..6, of the last step of the proof (standard library only).

k = 2m neighbours.  A symmetric function of k bits is a list of its values at s = 0..k.
(a) Every H with values in {-1,0,1} whose Fourier levels 0..MP vanish is 0 or +-parity.
(b) Every h with values in {-1,1} whose Fourier levels 1..MQ vanish is constant or +-parity.
"Levels up to M vanish" is tested in the equivalent form used in the text:
fixing any M of the bits leaves the mean unchanged (and equal to 0 in case (a)).
Run: python3 check_lemma.py
"""
from itertools import product
from math import comb

def window_sums(vals, k, M):
    e = k - M
    return [sum(comb(e, i) * vals[a + i] for i in range(e + 1)) for a in range(M + 1)]

for m in range(1, 7):
    k = 2 * m; p = m // 2
    MP = 3 * p + (m % 2)                      # neighbours pinned in step (a)
    MQ = 3 * p - 1 if m % 2 == 0 else 3 * p + 1   # levels killed in step (b)
    par = tuple((-1) ** s for s in range(k + 1)); neg = tuple(-v for v in par)
    solsA = [H for H in product((-1, 0, 1), repeat=k + 1) if not any(window_sums(H, k, MP))]
    assert set(solsA) == {tuple([0] * (k + 1)), par, neg}, (m, solsA)
    solsB = [h for h in product((-1, 1), repeat=k + 1) if len(set(window_sums(h, k, MQ))) == 1]
    assert set(solsB) == {tuple([1] * (k + 1)), tuple([-1] * (k + 1)), par, neg}, (m, solsB)
    print(f"m={m} (k={k}): MP={MP}, MQ={MQ}: only the expected functions")
