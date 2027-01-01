# Every symmetric neighbourhood with at most 8 cells

**Claim.** Let N = -N be a set of 4, 6 or 8 non-zero cells of Z^d, in any dimension d. A two-state
outer-totalistic rule f(c, s) (c = the cell, s = number of live neighbours in N) has no Garden of Eden
if and only if it is one of the six rules c, c+1, s, s+1, s+c, s+c+1 (mod 2).
This covers the von Neumann, hexagonal and Moore (Life-like) neighbourhoods and every other shape of
that size, including sparse ones.

The argument is written out as Theorem 2 in `../von-neumann-all-dimensions/WRITEUP.md`.

## Check it yourself (Python 3, standard library only)

    python3 verify_tree.py tree_m2.json     # 4 cells:     5 cases, instant
    python3 verify_tree.py tree_m3.json     # 6 cells:    63 cases, instant
    python3 verify_tree.py tree_m4.json.gz  # 8 cells: 2,120 cases, about 30 seconds

Each run must end with a line starting `VERIFIED`.

## Why a finite check proves a statement about infinitely many neighbourhoods

1. A symmetric neighbourhood with 2m cells is {±n_1, ..., ±n_m}. It is the image of the von Neumann
   neighbourhood {±e_1, ..., ±e_m} of Z^m under the homomorphism e_i -> n_i. So neighbourhoods
   correspond to quotients of Z^m. Each "node" in a tree file is one such quotient, given by a matrix P
   whose columns are n_1, ..., n_m.
2. A rule has a Garden of Eden as soon as two different finite patterns have the same image (Moore's
   theorem). Such a pair of "twins" only involves finitely many cells R. If a further quotient does not
   glue two cells of R together, the same twins still work there, with the same proof.
3. So a neighbourhood that is not itself a node inherits every certificate of a node above it, unless it
   glues two cells used by some certificate. Gluing two cells means the quotient factors through one of
   finitely many explicit "child" quotients. The verifier checks that every such child is again a node
   (up to renaming and negating generators) or is not a neighbourhood with 2m distinct cells.
4. Rules that are not candidates are excluded by a short identity proved for every symmetric
   neighbourhood (the "universal filter": the Fourier coefficients P_0, P_1, P_2 vanish, and Q_1 vanishes
   when all P_j do). The verifier recomputes that list from scratch.

The verifier checks (A) the candidate list, (B) twins for every candidate at every node, (C) closure.

## Files

- `verify_tree.py`: the independent verifier.
- `tree_m2.json`, `tree_m3.json`, `tree_m4.json.gz`: nodes and twin certificates. The last is 20 MB of
  text, so it is stored gzipped; the verifier reads it as it is.
- `spot.py`: end-to-end spot check on random neighbourhoods far outside the tree (run for 4 and 6 cells:
  474 random neighbourhoods, all covered). Usage: `python3 spot.py 3 1 150`.
- `generator/`: the search that produced the trees (needs numpy and python-sat). Not needed to verify.

## Status

Machine-checked by the verifier above; not read by a human expert. The method is a finite computation
for each size; it is not a uniform proof for all sizes, and nothing proves the search must terminate
for larger sizes. Ten cells was not attempted (the 8-cell search already has 2,120 cases).
