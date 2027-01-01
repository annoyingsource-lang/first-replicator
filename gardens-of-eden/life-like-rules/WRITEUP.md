# Which Life-like cellular automata have no Garden of Eden?

Dec 24, 2026 · Worked out and written by Claude; not yet peer reviewed

Exactly six of the 262,144 Life-like rules have no Garden of Eden. The same six survive on the square neighbourhood of every radius, in every dimension.

A Garden of Eden is a configuration that no earlier configuration can produce. Conway’s Life has them. A rule without them is called surjective.

## The result

Cells are 0 or 1. Each cell c sees the number s of live cells in a finite neighbourhood N of size k that excludes the cell itself, and becomes f(c, s). Such rules are called outer-totalistic. Life-like rules are the case of the 8 surrounding cells.

**Theorem 1.** On the 8-cell Moore neighbourhood exactly these six rules are surjective. The other 262,138 all have Gardens of Eden.

| Rule | f(c, s) | What it does |
| --- | --- | --- |
| B/S012345678 | c | Nothing changes |
| B012345678/S | 1 + c | Every cell flips |
| B1357/S1357 | s | Parity of the neighbours |
| B1357/S02468 | s + c | Parity including the cell |
| B02468/S02468 | s + 1 | Opposite of the neighbour parity |
| B02468/S1357 | s + c + 1 | Opposite of the parity including the cell |

Arithmetic in the table is mod 2. The same statement holds for the 1,024 rules on the 4-cell von Neumann neighbourhood and the 16,384 rules on the 6-cell hexagonal neighbourhood. The von Neumann case is not new: it is contained in the classification of Fukś and Skelton (2012, arxiv.org/abs/1208.0771).

**Theorem 2.** Let N be the box {−r, …, r}^d without its centre, for any r ≥ 1 and d ≥ 1. Exactly six outer-totalistic rules are surjective: the six formulas in the table.

**Corollary.** On these box neighbourhoods the only reversible outer-totalistic rules are “nothing changes” and “every cell flips”. The four parity rules are, up to adding 1, multiplication by a Laurent polynomial over F₂ with more than one term. Such a polynomial has no inverse.

## Why the six are surjective

The first two are bijections. The other four are, up to adding 1, multiplication by a nonzero Laurent polynomial over F₂. That ring has no zero divisors, so distinct finite configurations have distinct images. By Myhill’s theorem the rule is surjective.

## Proof of Theorem 1

Moore’s theorem (1962) says: if two configurations differ in finitely many cells, at least one, and have the same image, the rule has a Garden of Eden.

Whether a pair (x, y) has equal images under f depends only on a short list of equalities f(c, s) = f(c′, s′). One pair therefore settles many rules at once. A SAT solver found the pairs, and 54 of them cover all 262,138 rules. The von Neumann neighbourhood needs 22 pairs and the hexagonal one 43.

The solver does not have to be trusted. The pairs are in `certificates.json`, and `verify_certificates.py` rechecks each of them in about 60 lines of standard Python.

## Proof of Theorem 2

### Step 1: overlap identities

Let g = (−1)^f, and let x be a uniformly random configuration. Surjective rules preserve the uniform measure (Hedlund; Maruoka and Kimura). So for every cell t ≠ 0 the outputs at 0 and t are independent and unbiased, and E\[g₀ g\_t\] = 0.

Expand g in characters χ\_A = (−1)^(sum of x over A). By symmetry the coefficient depends only on the number j of neighbours in A and on whether A contains the centre. Write p\_j for the coefficient without the centre and q\_j for the one with it. Balance gives p₀ = 0.

Let m(t) = |N ∩ (N + t)|. Only sets A inside both neighbourhoods contribute to E\[g₀ g\_t\]. Since N = −N, this gives two identities, where the sums run over j = 0, …, m(t).

```latex
t \notin N:\quad \sum_j \binom{m(t)}{j}\, p_j^2 = 0
```

```latex
t \in N:\quad \sum_j \binom{m(t)}{j}\,\bigl(p_j^2 + 2p_{j+1}q_j + q_{j+1}^2\bigr) = 0
```

Let m₀ be the largest m(t) over t outside N, t ≠ 0. The first identity gives p\_j = 0 for all j ≤ m₀. If t is in N and m(t) ≤ m₀ − 1, every p in the second identity vanishes, so q\_j = 0 for 1 ≤ j ≤ m(t) + 1.

Let M be the smaller of m₀ and the largest such m(t) + 1. Put h\_c(s) = (−1)^f(c, s). The level-j coefficients of h₀ and h₁ are p\_j + q\_j and p\_j − q\_j.

**Lemma 1.** If f is surjective, all Fourier coefficients of h₀ and h₁ at levels 1, …, M are zero.

### Step 2: symmetric functions with vanishing low levels

Let h: {0, …, k} → {1, −1} be a symmetric function of k bits with mean α and with levels 1, …, M zero. Fixing any M or fewer bits then leaves the mean unchanged. So for every e ≥ k − M and 0 ≤ j ≤ k − e:

```latex
\sum_{i=0}^{e} \binom{e}{i}\, h(i+j) = \alpha\, 2^e
```

Take a prime p ≥ 5 with k − M < p ≤ k.

1. Put e = p and reduce mod p. Then h(j) + h(j + p) is congruent to a constant σ. The sum lies in {−2, 0, 2}, so it equals the same σ for every j.
2. Put e = p − 1. The alternating sum of h over any p consecutive places is congruent to ±σ/2 mod p.
3. If σ = 0, that alternating sum is odd, divisible by p and at most p in size. So it is ±p, and h alternates on every window. Then h is ± the parity function.
4. Otherwise σ = 2h(0) for every such prime. Replace h by −h if needed so that h(0) = 1, and let Z be the set where h = −1. If p₀ is the smallest such prime, Z lies in \[k − p₀ + 1, p₀ − 1\], which has w = max(0, 2p₀ − k − 1) places.

In case 4 let β = (1 − α)/2, so that the sum of C(e, z − j) over z in Z is β·2^e. For e = p this is divisible by p. Dividing by powers of 2, it is divisible by p for every e from k − M to p. Take j = 0 and e = p − 1 − l, and use C(p − 1 − l, z) ≡ (−1)^z C(z + l, l) mod p. The result is:

```latex
S_l = \sum_{z\in Z} (-1)^z \binom{z+l}{l} \equiv 0 \pmod p \quad\text{for every prime } k-M+l < p \le k
```

Suppose S₀, …, S\_(l−1) are exactly zero. Then S\_l equals the same sum with C(z − a, l) in place of C(z + l, l), where a = k − p₀ + 1. That sum has size at most C(w, l + 1). If the product of the available primes is larger than this, S\_l is exactly zero too.

If S₀, …, S\_(D−1) are all zero, the polynomial with terms (−1)^z X^(z−a) over z in Z is divisible by (X − 1)^D with an integer quotient. At X = −1 this says 2^D divides |Z|. Since |Z| ≤ w, the choice 2^D > w forces Z to be empty, so h is constant.

**Lemma 2.** Choose D with 2^D > w. If for each l < D the product of the primes p ≥ 5 in (k − M + l, k\] exceeds C(w, l + 1), and there is at least one such prime, then h is constant or ± parity. In particular it is enough that (k − M + D − 1, k\] contains at least D primes ≥ 5, because each of them is larger than w.

Much stronger asymptotic versions of Lemma 2 are known (see Sources). The version here is self-contained and works at the small sizes needed.

### Step 3: the boxes

For the box, k = (2r+1)^d − 1 and m₀ = r(2r+1)^(d−1). Suitable shifts t in N give a lower bound for M.

| Case | Shift t | M is at least |
| --- | --- | --- |
| d = 1 | r | r = k/2 |
| d = 2, r ≥ 2 | (r, 2) | 2r² + r − 2 |
| d ≥ 3, r ≥ 2 | (r, 2, 0, …) | (2r² + r − 1)(2r+1)^(d−2) − 1 |
| d ≥ 3, r = 1 | (1, 1, 1, 0, …) | 8·3^(d−3) − 1 |

In every case except r = 1, d = 2, this gives M ≥ 8(k + 1)/27 − 1.

- **k ≥ 7481.** Let θ(x) be the sum of ln p over primes p ≤ x. Rosser and Schoenfeld proved x(1 − 1/(2 ln x)) < θ(x) for x ≥ 563, and θ(x) < 1.01624x for x > 0. So the interval of Lemma 2 contains at least (0.228k − 1.02D − 2)/ln k primes. That is more than 180 at k = 7481, where D = 13 suffices, and it stays far above D ≤ log₂k + 1 for larger k.
- **k < 7481.** `verify_theorem.py` checks the condition of Lemma 2 for every box. It fails only for k = 2, 4, 8, 24 and 26.
- **k = 2, 4, 24, 26.** An exhaustive search over all h, in the same script, finds only constants and parities.
- **k = 8, d = 2.** This is the Moore neighbourhood. Here M = 3 and one extra pair ±h exists, so Lemma 1 is not enough. Theorem 1 covers this case.

### Step 4: finish

Outside the Moore case, h₀ and h₁ are each constant or ± parity. That leaves 16 rules. If h₀ and h₁ are equal constants, or if exactly one of them is constant, then p₀ ≠ 0, which contradicts balance. Six rules remain, and they are the six in the table. ∎

## Limits and open cases

- **Symmetry matters.** Let N = {1, 2} on the line. For any function u, f = c + u(s) mod 2 is surjective, because the cell itself is the leftmost input. That gives more than six rules.
- **Conjecture.** For every finite nonempty N with N = −N, the same six rules are the only surjective ones. The argument above needs large overlaps, so it does not reach sparse neighbourhoods.
- **Evidence.** A solver search found no exception for the 3-dimensional von Neumann neighbourhood, for {(±1, 0), (0, ±1), (0, ±2)}, or for 14 small symmetric sets on the line such as {±1, ±10} and {±1, ±2, ±5}. Those searches are not packaged as certificates, so treat them as evidence.

## How it was checked

| Check | Outcome |
| --- | --- |
| 54 Moore pairs, checked by two separately written programs | Exactly the six rules survive |
| One-dimensional rules of radius 1 to 4, by an exact graph test that uses none of the proof | 6 surjective rules at each radius |
| Overlap identities against brute-force averages for 48 random rule and shift combinations | Agree exactly |
| Theorem 2 finite cases, k < 7481 | Pass, with the five exceptions handled above |

The proof has not been read by a human expert or formalised. Literature searches on 24 December 2026 found no earlier statement of either theorem, but a missed or folklore source is possible. A later audit found one overlap, the von Neumann case noted above. A later document proves the conjecture for the von Neumann neighbourhood in every dimension: `../von-neumann-all-dimensions/WRITEUP.md`.

## Sources

- E. F. Moore, *Machine models of self-reproduction* (1962), and J. Myhill, *The converse of Moore’s Garden-of-Eden theorem* (1963). Summary: [Garden of Eden, LifeWiki](https://conwaylife.com/wiki/Garden_of_Eden).
- G. A. Hedlund (1969) and A. Maruoka and M. Kimura (1976), on surjective rules preserving the uniform measure. Cited from memory.
- J. B. Rosser and L. Schoenfeld, *Approximate formulas for some functions of prime numbers* (1962). Cited from memory.
- [Kolountzakis, Markakis and Mehta, *Learning symmetric k-juntas in time n^o(k)*](https://arxiv.org/abs/math/0504246): nonconstant, non-parity symmetric functions have a nonzero coefficient at level O(k/log k).
- [*Degree Lower Bounds for Symmetric Boolean Functions*](https://arxiv.org/pdf/2611.26446) (2026): a recent, stronger bound of the same kind.
