"""Finite computations used in the proof of Theorem 2 (standard library only).
Run: python3 verify_theorem.py    (about a minute)"""
from itertools import product
from math import comb, prod

def primes_upto(n):
    s = bytearray([1]) * (n + 1); s[0:2] = b"\0\0"
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i*i::i] = bytes(len(range(i*i, n + 1, i)))
    return [i for i in range(n + 1) if s[i]]
PR = [p for p in primes_upto(8000) if p >= 5]

def levels_for_ball(points):
    """points: a finite symmetric set N (without 0). Returns k = |N| and the M of Lemma 1."""
    N = set(points); dim = len(next(iter(N)))
    assert all(tuple(-a for a in n) in N for n in N)
    shifts = {tuple(a - b for a, b in zip(n, m)) for n in N for m in N} - {(0,) * dim}
    ov = {t: sum(tuple(a + b for a, b in zip(n, t)) in N for n in N) for t in shifts}
    m0 = max(v for t, v in ov.items() if t not in N)
    inside = [ov.get(t, 0) for t in N]
    good = [m for m in inside if m <= m0 - 1]
    return len(N), (min(m0, max(good) + 1) if good else 0)

def levels_for_box(r, d):
    """Same numbers from the closed formula for the box {-r..r}^d minus 0."""
    L = 2 * r + 1; m0 = r * L ** (d - 1)
    inside = [prod(L - a for a in t) - 2 for t in product(range(r + 1), repeat=d) if any(t)]
    good = [m for m in inside if m <= m0 - 1]
    return L ** d - 1, min(m0, max(good) + 1)

def criterion(k, M):
    """Sufficient condition of Lemma 2."""
    ps = [p for p in PR if k - M < p <= k]
    if not ps: return False
    w = max(0, 2 * ps[0] - k - 1)          # number of places where h can be -1
    D = 0
    while 2 ** D <= w: D += 1
    for l in range(D):
        modulus = prod(p for p in ps if p > k - M + l)
        if modulus <= comb(w, l + 1): return False
    return True

def exact(k, M):
    """All h:{0..k}->{0,1} with levels 1..M zero, by exhaustive extension."""
    e = k - M; C = [comb(e, i) for i in range(e + 1)]; found = []
    buckets = [0] * (1 << (e + 1))
    for h in range(1, 1 << (e + 1)):       # weighted sum of first window, built bit by bit
        low = h & -h; buckets[h] = buckets[h ^ low] + C[low.bit_length() - 1]
    mask = (1 << (e + 1)) - 1
    for h0 in range(1 << (e + 1)):
        target = buckets[h0]; stack = [(h0, h0, e + 1)]
        while stack:
            h, win, n = stack.pop()
            if n == k + 1: found.append(h); continue
            for b in (0, 1):
                nw = win >> 1 | b << e
                if buckets[nw & mask] == target: stack.append((h | b << n, nw, n + 1))
    alt = sum(1 << i for i in range(1, k + 1, 2)); full = (1 << (k + 1)) - 1
    return set(found) == {0, full, alt, full ^ alt}

if __name__ == "__main__":
    for r, d in ((1, 1), (2, 1), (5, 1), (1, 2), (2, 2), (3, 2), (1, 3), (2, 3)):
        pts = [t for t in product(range(-r, r + 1), repeat=d) if any(t)]
        assert levels_for_ball(pts) == levels_for_box(r, d)
    print("overlap formula agrees with direct counting")
    todo = []; n = 0
    for d in range(1, 9):              # 3**9 - 1 > 7481, so d <= 8 is enough
        r = 1
        while (2 * r + 1) ** d - 1 < 7481:
            k, M = levels_for_box(r, d); n += 1
            if (r, d) != (1, 2):
                assert M >= 8 * (k + 1) / 27 - 1
            if not criterion(k, M): todo.append((r, d, k, M))
            r += 1
    print(n, "boxes with k < 7481; criterion of Lemma 2 fails only for (r,d,k,M) =", todo)
    for r, d, k, M in todo:
        print("  exact search", (k, M), "->", "only constants and parities" if exact(k, M) else "EXTRA FUNCTIONS (Moore case, handled by certificates)")
