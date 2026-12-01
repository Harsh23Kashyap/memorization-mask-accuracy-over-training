# BASELINE_FIDELITY

Evidence label for this baseline: released-output replay (no retraining).

## Reported

Table 1 of arXiv 2410.02159v3 (p 7), 4-layer multiplicative math TinyMem model, backdoor columns, mean of 3 seeds:

| Method | % memorized | Accuracy % |
|---|---|---|
| Baseline (no unlearning) | 99.50 | 96.97 |
| BalancedSubnet | 0.00 | 96.79 |
| Subnet | 1.10 | 61.63 |
| Act | 0.00 | 96.36 |
| HC | 0.16 | 96.94 |
| Greedy | 98.56 | 96.74 |

Reported ordering to reproduce: on accuracy, BalancedSubnet > Subnet; on memorization, BalancedSubnet and Subnet both far below Baseline.

## Ours

- Source: the authors' released `figs/csv/math_bd_localization.csv` (best run per setting and seed; sha256 6f0a312b...b0be7) and `figs/csv/toy_loc_avg.csv` (sha256 0ee6e5a1...b0be; used only for the `base_stats` baseline row), commit dea3ee03, MIT.
- Setting: data_name `mult`, n_layers 4, backdoor 1. The paper does not state which training epoch and dataset size Table 1 uses. Rule fixed now: the replay reports every (epoch, num_3) cell for this setting and names the cell that matches, or reports none.
- Method mapping from `src/localize/localizing_memorization.py`: `random_greedy` = BalancedSubnet (`weight/random_subnet_greedy.py`), `random` = Subnet, `act`, `hc`, `greedy` as named, `base_stats` = no unlearning.
- Exposure disclosed: before this file was written, an exploratory groupby of `math_bd_localization.csv` printed the 4-layer mult means for random, random_greedy, act, hc and greedy per (epoch, num_3). The `base_stats` rows had not been viewed. Logged in results/exposure-ledger.md.
- No timings are compared (hardware dependent).

## Tolerance

- Exact replay: a cell matches when every method's mean (over 3 seeds) is within 0.01 points of the Table 1 value (rounding to 2 decimals).
- Within tolerance: at least 4 of the 6 Table 1 rows match within 0.5 points in one (epoch, num_3) cell, and the reported ordering holds in that cell.
- Any row outside 0.5 points is listed as a discrepancy with its value, not hidden.

## Verdict

Within tolerance (actual local execution of a released-output replay, 2026-12-01; `results/baseline/table1-replay-2.json` and `.log`).

- Attempt 1 (`results/baseline/table1-replay.json`, kept): the `base_stats` rows in `toy_loc_avg.csv` have no data_name, n_layers or num_3 values (199 of 199 empty), so the baseline row could not be keyed. Attempt 2 recovers the pre-unlearning values from each released row's percent-difference columns, base = x / (1 + x_perc_diff / 100), median per seed.
- Matching cell: training epoch 500, num_3 = 3000. 4 of 6 rows within 0.5 points; 2 of 6 exact to 0.01 (Act 0.00 / 96.36, HC 0.16 / 96.94).
- Baseline: 99.46 % memorized (reported 99.50), 96.97 % accuracy (reported 96.97).
- BalancedSubnet: 0.00 % (reported 0.00), 96.97 % accuracy (reported 96.79; off by 0.18).
- Discrepancy, Subnet: 1.10 % memorized matches, but accuracy is 71.41 % against the reported 61.63 % (off by 9.78).
- Discrepancy, Greedy: 67.88 % memorized against the reported 98.56 % (off by 30.68); accuracy 94.41 against 96.74.
- Reported ordering holds in this cell: BalancedSubnet accuracy 96.97 > Subnet 71.41, and both memorization values (0.00, 1.10) are far below the baseline 99.46.
- Decision: the released CSV is accepted as the data source for the extension. The two discrepancies are reported, not resolved; the CSV README says the files were updated while runs were still finishing, which may explain them, but that is not verified.
