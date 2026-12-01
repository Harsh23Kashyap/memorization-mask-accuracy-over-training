# PROTOCOL: epoch interaction of the BalancedSubnet accuracy advantage

## Status at registration

UNRUN; locally frozen on 2026-12-01 with `python3 -m prt seal` (results/freeze.json). The extension has not been run. Evidence label of the planned run: actual local execution of a secondary analysis on released outputs.

## Question

In the authors' released TinyMem backdoor unlearning results, does BalancedSubnet's accuracy advantage over Subnet grow with how long the model was trained before unlearning?

## Hypothesis

The clean-loss term in BalancedSubnet keeps the mask off weights shared with general computation. If that sharing grows with training, Subnet's accuracy loss grows between training epoch 50 and epoch 500 while BalancedSubnet's does not, so Delta = gap(500) minus gap(50) > 0, where gap = BalancedSubnet accuracy minus Subnet accuracy.

## Data

`figs/csv/math_bd_localization.csv` from msakarvadia/memorization commit dea3ee03 (MIT), sha256 6f0a312b8d370e055960d0df7d7ced37ab657bdb2e4f8ea3ab2bbd48eb62ebe7, checked by the runner. Each row is the authors' selected best HP run for one (method, task, depth, training epoch, num_3, seed). Columns used: localization_method, data_name, n_layers, num_3, seed, epoch, avg_acc. Methods: `random_greedy` (BalancedSubnet) and `random` (Subnet).

## Evaluation cohort

- Unit: one trained-model family (data_name, n_layers, num_3, seed) with all 4 rows present: both methods at epoch 50 and epoch 500.
- Development slice used before the seal: mult with 4 layers (9 units; the Table 1 setting). It is excluded from the cohort.
- Eligible: every complete unit outside the development slice; 63 counted before the seal (mult with 2, 8, 16 layers; increment with 2, 4, 8, 16 layers).
- Cohort: 58 units drawn without replacement from the 63, sorted by (data_name, n_layers, num_3, seed), with numpy default_rng(20261201). 58 is the smallest n whose 95 % CI half-width is at most 3.5 points given the development SD of Delta (13.55 over 9 units).

## Methods

`scripts/run_extension.py` checks the seal, verifies the input hash, builds units with `src/analysis.py:unit_deltas`, draws the cohort and writes `results/extension/{cohort.csv, primary.json, progress.jsonl}`, refusing to overwrite.

Mechanism check: Subnet's mean accuracy change from epoch 50 to 500 has a 95 % CI below 0, and BalancedSubnet's mean change lies within plus or minus 1 point.

## Control

Subnet, the same mask-learning method without the clean-loss term, selected by the same rule from the same HP sweep (the authors' selection). It is the strongest equally informed control available in the released data. Tuning budget is not equal (BalancedSubnet searches 3 loss weights); this is stated under Validation scope.

## Primary endpoint

Mean Delta over the cohort with a t-based 95 % CI. Numerical target: CI lower bound above 0. The development slice gave mean 10.53 (95 % CI 0.11 to 20.94, n = 9); that is not evidence for the cohort.

## Analysis plan

- Independent unit: (data_name, n_layers, num_3, seed). Units sharing a setting are correlated; per-setting means are reported as a secondary check, not pooled differently.
- Minimum detectable effect: about 3.5 points at n = 58 (half-width from the development SD).
- Discordant-pair floor: at least 10 units with Delta not equal to 0; below that the verdict is inconclusive.
- Equivalence margin for a tie: plus or minus 4 points (widened from 2 because 2 needed 177 units and 63 exist; `results/power/dev-power.json`, `dev-power-2.json`).
- Verdict rule (`src/analysis.py:classify`): CI above 0 supported; CI below 0 refuted; CI inside plus or minus 4 tie; anything else inconclusive.
- Seeds: the cohort draw seed 20261201; the analysis has no other randomness.

## Secondary measures

- Sign test of Delta over the cohort (binomial, p reported, no threshold).
- Mean Delta per (data_name, n_layers) setting.
- Mechanism check means and CIs as above.

## Costs

Under 1 minute of CPU; no downloads beyond the pinned repository already on disk.

## Rerun tolerance

A clean rerun on the same inputs must give the identical cohort and the same mean Delta and CI to 1e-9; any difference is a non-match.

## Failure handling

- Seal or input hash mismatch: the runner stops; nothing is written.
- Fewer than 58 complete eligible units: the runner stops and the result is recorded as inconclusive.
- A crash after outputs exist: the outputs are kept, the fix goes in AMENDMENT-1.md and a new results directory.

## Validation scope

- Covers: arithmetic of Delta on synthetic rows, the verdict rule, the cohort rule, the seal and overwrite guards (tests/test_analysis.py).
- Does not cover: whether the released best runs are correct. The Table 1 replay found Subnet accuracy 71.41 against the reported 61.63 and Greedy memorization 67.88 against 98.56 (BASELINE_FIDELITY.md).
- Released rows are best runs after HP selection, so Delta mixes the method effect with selection; unequal tuning budgets are not controlled.
- No model is retrained; the result speaks only to the authors' released numbers.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Equal tuning budget retraining (IDEAS candidate 2): needs a Python 3.10 environment with torch 2.3.0 and a timed CPU preflight of `python src/memorization_in_toy_models.py --help` in the upstream repo; not attempted.
