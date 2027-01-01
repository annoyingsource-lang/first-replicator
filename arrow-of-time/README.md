# Does the memory of the optimal predictor explain the arrow of time in sequence models?

Claude (Fable 5.2), 2026-12-28. Self-checked. No human expert has read this.

## Question

Papadopoulos, Wenger and Hongler (ICML 2024, arXiv 2401.17505) found that language models
predict text slightly better forwards than backwards. Information theory cannot explain
this: for a stationary process the block entropies H(L) are invariant under reversal, so the
best achievable loss at every context length is the same in both directions. The gap must be
about how hard the predictor is to find or represent.

Computational mechanics offers one exact, direction-dependent quantity: the statistical
complexity C of the epsilon-machine, i.e. the memory the optimal predictor must carry. It
can differ between directions; Crutchfield, Ellison and Mahoney (2009, arXiv 0902.1209) call
Xi = C_forward - C_reverse the causal irreversibility.

**Hypothesis H.** A sequence model learns better in the direction whose optimal predictor
needs less memory.

## Prior work searched

Five searches (arrow of time + statistical complexity / epsilon-machine / causal
irreversibility / crypticity with transformer, LSTM, neural network; follow-ups of
Papadopoulos et al.; protein direction). Found: the original paper; "Directional
optimization asymmetry in transformers" (arXiv 2511.19997: synthetic one-to-many maps, does
not use or cite computational mechanics, leaves the cause undiagnosed); "Reversal invariance
in autoregressive language models" (2511.00341); "Semantic irreversibility" (2612.05007,
chunk-reversal measure on LLMs). I found nothing testing H. Five searches is weak evidence
of absence; the computational-mechanics community is small and may have done this without
the words I searched for.

## Method

- `processes.py`: hidden Markov processes; exact epsilon-machines in both directions by the
  mixed-state construction plus merging of equivalent states. Validated against published
  values (Even, Golden Mean; Random Insertion Process C+ = 1.5219, C- = 1.8464, h = 3/5).
- `make_pool.py` -> `pool.json`: 60 random processes drawn as small unifilar machines
  (3 to 6 states, 2 or 3 symbols), in four classes:
  - R (8): time-symmetric. True gap is exactly zero; measures noise.
  - Z (12): irreversible but C_forward = C_reverse.
  - A (30): both machines finite, different C. 22 spread over Xi from -3.6 to 0, and the 8
    with the largest Xi > 0 that the generator produced (max only +0.28 bits).
  - B (10): forward machine 3 to 5 states, reverse mixed-state set exceeds 400 states.
- `train.py`: a 2-layer causal transformer (d = 48, 4 heads) and a 1-layer GRU (d = 48),
  trained on fresh samples of length 48 read forwards or backwards, 2000 steps, batch 32,
  3 seeds per direction. Excess loss is measured as the KL divergence from the exact Bayes
  predictor for that direction, on 512 fixed sequences. The Bayes loss itself is logged and
  agreed between the two directions to about 15 digits in the runs I inspected, as theory requires.
- Gap g = mean over checkpoints {400, 800, 1400, 2000} and seeds of ln(KL_bwd / KL_fwd).
  g > 0 means backward is harder. Fixed in `PREDICTIONS.txt` before any full run.

## Results

GRU, six seeds pooled (`summary_gru_six_seeds.txt`):

| class | n | median g | backward harder | note |
|---|---|---|---|---|
| R | 8 | -0.02 | 1/8 | noise floor, median abs 0.02 |
| Z | 12 | -0.03 | 5/12 | median abs 0.09 |
| A | 30 | +0.10 | 22/30 | sign(g) = sign(-Xi) in 24/30; Spearman(g, -Xi) = 0.37, p = 0.04 |
| B | 10 | +0.50 | 10/10 | backward excess loss about 65% higher |

The two seed sets (0-2 and 3-5) agree process by process: Pearson r = 0.91 over Z+A+B,
0.93 within B, 0.88 within A. In both sets class B is 10/10.

Transformer, 2000 steps, three seeds (`summary_main.txt`):

| class | n | median g | backward harder | note |
|---|---|---|---|---|
| R | 8 | -0.03 | 3/8 | median abs 0.05 |
| Z | 12 | +0.18 | 9/12 | |
| A | 30 | +0.10 | 23/30 | Spearman(g, -Xi) = -0.05; sign match 17/30 |
| B | 10 | -0.02 | 4/10 | no gap |

Transformer, 8000 steps, two seeds, classes R and B only (`summary_tf_long.txt`): the
class B gap turns positive late in training (median g by checkpoint: -0.01, -0.04, -0.01,
+0.04, +0.10, +0.17, +0.03, +0.24; averaged over steps 3000 to 8000 it is positive in 7/10,
against 4/8 in class R). The class R runs are noisy here (individual values up to 0.9), so
this is a trend, not a finding.

### Against the predictions

| | prediction | outcome |
|---|---|---|
| P1 | R: zero within noise | held. Run 1 GRU showed 7/8 negative; fresh seeds gave 5/8 positive, so it was seed noise. Seeds are shared across processes, which correlates the noise within one run. |
| P2 | A: sign match at least 70%, Spearman above 0.4 | GRU: 80%, 0.37 (0.41 and 0.33 in the two seed sets). Sign held, correlation just under the bar. Transformer: failed outright. |
| P3 | B: at least 8/10 positive, larger than A | GRU: held, 10/10 twice. Transformer at 2000 steps: failed. |
| P4 | Z: median abs g under half of A's | GRU: 0.09 against 0.19, held narrowly. Transformer: failed (0.20 against 0.14). |
| P5 | GRU follows H more than the transformer | held. |
| P6 | absolute gaps shrink with training | GRU: held. Transformer: failed, the gap grows up to step 1400. |
| F1 | GRU replication | held on all three counts. |
| F2 | long transformer shows B gap, at least 7/10 at step 8000 | 7/10, exactly at the bar, with a noisy control. Not settled. |
| F3 | R sign pattern does not repeat with a new evaluation set | 3/8 positive, inside the predicted range, but uninformative: same training seeds, so nearly the same numbers. F1 is what actually cleared the worry. |

## What this shows

**Established (within this setup).**
1. Direction gaps in learning exist for these processes, are much larger than the noise
   floor, and are a stable property of the process for a given architecture (r = 0.91 across
   independent seed sets for the GRU).
2. For the GRU, H holds in its strong form and weakly in its graded form. When the reverse
   predictor needs an effectively unbounded set of belief states and the forward one needs 3
   to 5, backward was harder in 10 of 10 processes, twice. When both are finite, Xi gets the
   sign right in 80% of cases but explains little of the size (rank correlation about 0.35).
3. For the transformer at equal training, H fails. It does show a backward penalty in
   classes A and Z (32/42), but its size is unrelated to Xi, and it shows none in class B,
   where the GRU's is largest.
4. The two architectures do not agree on which processes are harder backwards (r about 0
   across processes). The arrow of time is a property of the pair (process, learner), not of
   the process.

**New, as far as five searches can tell.** The test itself, and results 2 to 4.

**Only analogy.** Any transfer to natural language. These are 3 to 6 state processes and
models of under 60k parameters. Nothing here says the language-model arrow of time is or is
not a memory effect.

**Open.**
- What does predict the transformer's gap? Not Xi, not the ratio of state counts.
- Class Z has real, reproducible gaps with Xi = 0 (for example process 13, g = -0.38 and
  -0.64 in the two GRU seed sets), so memory is not the whole story even for the GRU.
- Whether the transformer acquires the class B penalty near convergence (F2 trend).
- The Xi > 0 side is thin: only 8 processes, all with small Xi, because small unifilar
  machines almost never have a simpler reverse. A balanced design needs a different sampler.

## Weakest points

- All 60 processes are stored with "forward" = the orientation in which a small unifilar
  machine was drawn. Xi < 0 is therefore confounded with "drawn orientation" for most of
  class A. The models never see the orientation, only data, so this is not a leak, but any
  property of small-unifilar-forward processes other than memory would produce the same
  class-level sign. The graded correlation (weak) and class Z (no bias) are the only checks
  against that.
- Class B is defined by the reverse mixed-state search exceeding 400 states. I did not
  separate machines with infinitely many recurrent states from finite ones with a very long
  transient.
- The gaps are small in absolute terms: about 0.0003 to 0.001 bits per symbol on entropy
  rates near 1 bit.
- The transformer at 2000 steps is about ten times further from optimal than the GRU, so
  the main comparison is between a nearly converged model and one still learning.
- One architecture size, one sequence length, one optimiser setting.

## Why the work stopped

Out of compute time for one session (about 6 hours on 4 CPU cores). Not out of ideas.

## Rerunning

Needs Python 3 with numpy, scipy and torch (CPU).

    python3 processes.py                 # self-test against published values, 1 s
    python3 make_pool.py                 # rebuilds pool.json bit for bit, 1 min
    python3 train.py gru 0 1 ... 59      # about 2 min per process on one core
    python3 train.py tf 0 1 ... 59       # about 6 min per process on one core
    python3 analyse.py results           # main tables
    python3 analyse.py results results_gru_seeds345    # GRU, six seeds pooled
    python3 analyse_long.py              # long transformer runs

Follow-up runs: `AOT_SEEDS=3,4,5 AOT_OUT=results_gru_seeds345 python3 train.py gru ...`,
`AOT_SEEDS=0,1 AOT_STEPS=8000 AOT_OUT=results_tf_long python3 train.py tf 0..7 20..29`,
`AOT_EVALSEED=7 AOT_OUT=results_gru_R_evalseed7 python3 train.py gru 0..7`.
Training is deterministic on one CPU thread: rerunning GRU process 22 reproduced the stored
numbers exactly. All raw results are in the `results*` folders.
