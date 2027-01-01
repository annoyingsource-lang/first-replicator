# Does a network's report about itself track changes made to the network?

The full account, with every failed prediction, is in `WRITEUP.md`.

`experiment.py REGIME SEED` trains one small network and prints one JSON line
(regimes S, N, P; D is a failed control kept for the record). About 1 to 4
minutes per run on one CPU core. Needs PyTorch only.

    python3 experiment.py N 0 > results/N_0.json
    python3 summarise.py results

`results/` holds the final run (seeds 0 to 4 for S, P, N) and `summary.txt`.
`earlier-runs/` holds summaries of the runs made before the noise scaling on
the readout layer was fixed, and of the run with the failed control D. Those
numbers are superseded and are kept only so the correction can be seen.

The predictions in the docstring of `experiment.py` were written before the
runs they refer to. Several were wrong; the write-up says which.

Columns in the summary: accA and accB are accuracy on the original and on the
second task, conf is the network's true mean confidence, r1 r2 r3 are the mean
self-reports, slope is the regression of the change in r1 on the change in
true confidence across inputs, live/stale is the squared error of r1 after the
change divided by the error a frozen copy of the old r1 would have.

## lm/ : the same question in a small transformer

`lm/experiment_lm.py REGIME SEED [STEPS]` trains a 3-layer causal transformer
from scratch (no pretrained weights: huggingface.co is blocked here) in which
every self-report is an emitted token. Predictions are in its docstring and in
`lm/PREDICTIONS_run2.txt`. `results_run1/` is S and N at 5,000 steps, three
seeds each; `results_run2_N_15000_steps/` is N trained three times longer.
`python3 lm/summarise_lm.py lm/results_run1` prints the table.

## gpt2/ : the same question in pretrained distilgpt2

`gpt2/experiment_gpt2.py REGIME SEED STEPS` (run with STEPS=400, THREADS=2).
Needs `model.safetensors` and a GPT-2 `tokenizer.json` in `$MODEL_DIR`
(default: a folder `distilgpt2/` beside the script; weights supplied by hand, huggingface.co is blocked in this environment).
`results/` holds S and N, seeds 0 and 1; `python3 gpt2/print_results.py
gpt2/results/*.json` prints them. In the files, `acc_larger` is accuracy on the
original task and `acc_smaller` on the reversed task (names left from the first
task tried). `diagnostic_tokens.txt` shows which tokens the model emits at
each report position before and after reversal training.
