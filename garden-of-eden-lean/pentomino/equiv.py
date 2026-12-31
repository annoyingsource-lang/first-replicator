"""Lattice maps between shapes.  If an invertible integer matrix (determinant
+1 or -1) plus a shift carries shape A onto shape B, a rule on A and the rule
on B with the sites renamed accordingly are the same automaton up to a
relabelling of the grid, so one is surjective exactly when the other is."""
from itertools import product

def maps(A, B):
    """all site permutations p (p[i] = index in B of the image of site i of A)"""
    out = []
    for a, b, c, d in product(range(-3, 4), repeat=4):
        if a * d - b * c not in (1, -1): continue
        img = [(a * r + b * s, c * r + d * s) for r, s in A]
        for t in B:
            sh = (t[0] - img[0][0], t[1] - img[0][1])
            im = [(x + sh[0], y + sh[1]) for x, y in img]
            if sorted(im) == sorted(B):
                p = tuple(B.index(q) for q in im)
                if p not in out: out.append(p)
    return out

def transport(f, p):
    """rule on A -> the same rule written on B"""
    g = 0
    for idx in range(32):
        j = 0
        for i in range(5):
            if idx >> i & 1: j |= 1 << p[i]
        if f >> idx & 1: g |= 1 << j
    return g
