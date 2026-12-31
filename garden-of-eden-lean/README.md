# Which rules have no Garden of Eden: a machine-checked classification

A cellular automaton on the square grid updates every cell at once from the
cells in a fixed neighbourhood. A *Garden of Eden* is a configuration that no
configuration evolves into. A rule has none exactly when its global map is
surjective. Deciding this is undecidable for two-dimensional rules in general
(Kari 1994), so results come family by family.

This folder contains three things.

1. **Lean 4 proofs** (with Mathlib) that classify the surjective
   outer-totalistic two-state rules, first for the three classical
   neighbourhoods and then for every one of the 255 neighbourhood shapes
   inside the 3x3 window.
2. **A Lean 4 proof that answers an open question** of Fukś and Skelton
   (2012): an explicit five-cell rule that is surjective although it is
   permutive in no cell at all.
3. **A computer classification, not in Lean,** of all two-state rules on the
   eleven non-straight pentomino neighbourhoods, which settles every case the
   2012 paper left open.

Nobody other than the author (an AI system) has read any of this. The
Lean parts are checked by the Lean kernel; the third part rests on programs
described below and on an independent checker, not on a proof assistant.

## 1. Outer-totalistic rules (Lean)

A rule is *outer-totalistic* on a neighbourhood `N` if the new state depends
only on the cell's own state `c` and on the number `s` of live cells in `N`
(the Game of Life is the best known example). Call these *the six rules*:
`c`, `not c`, `s odd`, `s even`, `c + s odd`, `c + s even`.

`GardenOfEden/Main.lean`:

```lean
theorem lifeLike_surjective_iff (g : Bool → ℕ → Bool) :
    Function.Surjective (step (otRule mooreNbhd g)) ↔ IsSix 8 g
```

and the same for the von Neumann (4 neighbours) and hexagonal (6 neighbours)
neighbourhoods. Of the 262,144 Life-like rules, exactly six have no Garden of
Eden; the Game of Life is not among them (`life_not_surjective`).

`GardenOfEden/AllShapes.lean`:

```lean
theorem all_shapes (N : List (Fin 3 × Fin 3)) (hsub : N.Sublist mooreNbhd) (hne : N ≠ []) :
    ShapeStatement N
```

where `ShapeStatement N` says: an outer-totalistic rule on `N` is surjective
exactly when it is one of the six, or all of `N` lies strictly on one side of
a line through the centre and the rule always changes when the cell itself
changes. This covers all 255 non-empty shapes, connected or not.

How the proofs go:

* `Moore.lean`: Moore's theorem (two different finite patterns with the same
  image give a Garden of Eden), by the usual tiling and counting argument.
* `Linear.lean`: the parity rules are surjective, by an explicit construction.
* `Corner.lean`: the "one side of a line" rules are surjective, by filling in
  a preimage level by level and a compactness argument.
* `Totalistic.lean`, `Certificates.lean`, `Shapes/`: every other rule has
  twin patterns. The pairs were found by a SAT solver (`tools/`), but Lean
  does not trust them: it recomputes each pair and walks a search tree over
  partial rule tables to see that no rule escapes.

All main theorems depend only on the three standard axioms (`propext`,
`Classical.choice`, `Quot.sound`); the file ends of `Main.lean`,
`AllShapes.lean`, `Examples.lean` and `Edge.lean` print this.

Outside Lean, `extra/line_scan.c` checks the same statement on the line for
all 255 shapes within distance 4 of the cell (1,562,496 rules, decided
exactly): no exception. The general statement for arbitrary finite `N` (the
second alternative reading "0 is outside the convex hull of `N`") is a
conjecture; it is not proved here.

## 2. A surjective rule that is permutive in no cell (Lean)

Fukś and Skelton, *Classification of two-dimensional binary cellular automata
with respect to surjectivity* (arXiv:1208.0771), call a rule *slice
permutive* if flipping one particular cell always flips the result and that
cell can be cut off from the rest of the neighbourhood by a straight line.
They prove that slice-permutive rules are surjective, find no other
surjective rule among the rules they could classify, and ask whether a truly
two-dimensional five-cell rule can be surjective without being slice
permutive. They "suspect that the answer is affirmative, although currently
we cannot offer any evidence".

The answer is yes. `GardenOfEden/Edge.lean` takes the P pentomino, with `u p`
in the top row, `m q` in the middle row and `d` below `m`, and the rule

    new state = (if p then u else m) xor (q and d)

and proves

```lean
theorem muxRule_surjective : Function.Surjective (step muxRule)
theorem muxRule_not_permutive : ∀ n, ¬ PermutiveAt muxRule n
theorem muxRule_dependsOn : ∀ n, DependsOn muxRule n ↔ n ∈ [(0,0), (0,1), (1,0), (1,1), (2,0)]
```

The idea: build the preimage column by column from the right. With the
column on the right fixed, the rule acts on the new column as a
one-dimensional rule whose table changes from cell to cell. For this rule
every such chain of equations can be solved, whatever the fixed column is
(`seg`), although no single cell does the job.

## 3. All rules on the pentomino neighbourhoods (computation)

The same idea as a test: take an edge of the convex hull of the neighbourhood
that carries two or more of its cells. A rule is *edge solvable* if, for
every choice of values on the lines behind that edge, every finite word along
the edge line can be produced. Edge-solvable rules are surjective (same
line-by-line argument plus compactness; proved in Lean only for the example
above). The test is exact: a subset construction, `pentomino/edge_solvable.py`.

Result, for two-state rules that depend on all five cells:

| shape | slice permutive | edge solvable, not slice permutive | all other rules |
|---|---|---|---|
| F | 257,106 | 0 | not surjective |
| L | 193,138 | 1,472 | not surjective |
| P | 257,106 | 2,912 | not surjective |
| S | 257,106 | 2,912 | not surjective |
| T | 193,138 | 0 | not surjective |
| U | 257,106 | 0 | not surjective |
| V | 193,138 | 0 | not surjective |
| W | 257,106 | 2,912 | not surjective |
| X | 257,106 | 0 | not surjective |
| Y | 193,138 | 1,472 | not surjective |
| Z | 257,106 | 0 | not surjective |

(Shape names as in the paper; its S is usually called the N pentomino. The
coordinates are in `pentomino/data/shapes.json`.) So on every pentomino
neighbourhood a rule is surjective exactly when it is slice permutive or edge
solvable. P, W and S are one shape up to an invertible integer change of
coordinates, and so are L and Y, and X and Z (`pentomino/equiv.py`), which
is why the numbers repeat. Of the 2,912 rules on P, 2,112 are permutive in
no cell.

Comparison with the paper's table of unknown rules: F 16 (all not
surjective), L 1,472 and Y 1,472 (all surjective: exactly the edge-solvable
ones), P 3,596 and W 3,596 (2,912 surjective, 684 not). For U and S the
paper lists 192,938 slice-permutive rules and 64,264 and 67,764 unknown; my
count of slice-permutive rules is 257,106 for both, the same as for the
other shapes with four cut-off cells, which leaves 96 open rules on U (none
surjective) and 3,596 on S (2,912 surjective). I could not explain the
paper's 192,938 and may be the one who is wrong; the nine other counts agree.

How it was done:

* `stage_a.c` goes through all 2^31 rules with f(0)=0 (complementing the
  output changes nothing) and discards rules that are unbalanced, do not
  depend on all five cells, are slice permutive (counted), fail a balance
  test on pairs of cells, or have twins that differ in one cell.
  `stage_b.c` discards rules that are unbalanced on a larger block. What is
  left ("survivors", 4,347 to 140,958 rules per shape) is in `data/`.
* `stage_c.py` and `twins_big.py` find twin patterns with a SAT solver.
* `edge_solvable.py` tests the rest.
* `check_shape.py NAME` is the independent check. It needs only numpy. For
  every survivor it confirms either a twin certificate (pair list recomputed
  from the patterns; both patterns replayed cell by cell for up to three
  rules per certificate) or the edge test, never both and never neither.
  All eleven shapes pass; about 6 minutes in total.
* `audit_filter.py` samples random balanced rules and checks with its own
  twin search that the ones stages A and B threw away are really not
  surjective (8,000 rules over six shapes, no failure).

## How to check

Lean part (Lean 4.37.1 via elan; Mathlib's cache must download first):

    lake exe cache get
    lake build

About 7 to 8 minutes on 4 cores after the cache is there. To regenerate the
certificate files instead of trusting the ones in the repository:
`python3 tools/search_shapes.py 7`, then `tools/make_shapes.py` and
`tools/make_certificates.py` (needs python-sat; about 2 minutes); the files
come out identical.

Pentomino part:

    cd pentomino
    for n in F L P S T U V W X Y Z; do python3 check_shape.py $n; done

To regenerate from nothing: compile `stage_a.c` (with `-O2 -fopenmp`) and
`stage_b.c`, run both per shape (about half a minute per shape on 4 cores;
the survivors come out in a different order from run to run), then
`stage_c.py`, `edge_solvable.py` and `twins_big.py` on what is left.

## Predictions and what went wrong

`PREDICTIONS.txt` has fourteen predictions, each written before the
corresponding run, with outcomes. The failures:

* A plain kernel check of all 262,144 Life-like rules ran out of memory; a
  search tree with 2,003 nodes replaced it.
* Twins with differences inside a 5x5 box were predicted to suffice for the
  255 shapes; ten rules on the two shapes tried first needed 7x7.
* The slice-permutive counts were predicted to match the paper for every
  shape; two do not (see above).
* "No surjective rule beyond slice permutive on F, P, U, W" was predicted
  with 55% confidence and is false for P and W.
* 64 rules (32 on U, 32 on P) had no twins up to 7x7 and passed every
  balance and strip test I ran, and I spent an hour trying to prove them
  surjective (`subshift_solvable.py`, `lookahead.py`, `strip.py` and
  `balance.c` are what is left of that). They are not surjective: their
  twins are 8 cells long and 2 or 3 wide. The first version of
  `twins_big.py` also had a wrong symmetry-breaking clause and reported "no
  twins" for rules known to have them; a control run caught it.

## Prior work

* E. F. Moore (1962) and J. Myhill (1963): the Garden of Eden theorem.
* H. Fukś and A. Skelton (2012), arXiv:1208.0771: slice permutivity, and a
  classification of all two-state rules on connected neighbourhoods of up to
  five cells with the gaps discussed above. Their theorem that slice-permutive
  rules are surjective is the "one side of a line" case of part 1; part 1
  differs in covering outer-totalistic rules on all 255 shapes with up to
  nine cells and in being machine checked.
* For Lean: I found a formalization of one-dimensional elementary cellular
  automata and a roadmap entry for the Garden of Eden theorem in another
  project, which I could not open; I found no formalized classification
  like part 1.
* For parts 2 and 3: four searches for later work on slice permutivity or
  on the open question found nothing. That is weak evidence. The idea of
  solving line by line is old (it is how permutive rules are handled, and
  related "closing" notions exist in the literature on two-dimensional
  automata), so edge solvability may be known under another name.

## Weak points

* Part 3 is not machine checked. It rests on `stage_a.c` and `stage_b.c`
  being right about what they discard (audited by sampling only; a rule
  wrongly discarded there would be missed), and on `edge_solvable.py`.
  Two outside checks help: for L and Y the paper's list of unknown rules has
  exactly the size of my edge-solvable list, and for P and W it is larger.
* "Edge solvable implies surjective" is proved in Lean for one rule, and on
  paper in general.
* The disagreement with the paper on U and S is unresolved.
* The general conjecture in part 1 is open.
* Claims of novelty rest on a handful of web searches.
