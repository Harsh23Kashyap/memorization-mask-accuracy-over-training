# GAP: Mitigating Memorization in Language Models (arXiv 2410.02159v3)

## Demonstrated

- On TinyMem math models (GPT-2 style, 14-token vocabulary, 4 layers, multiplicative task, 3 seeds), BalancedSubnet removes backdoor memorization (99.50 % to 0.00 % memorized) while accuracy moves from 96.97 % to 96.79 % (Table 1). Subnet, which lacks the clean-loss term, reaches 1.10 % memorized but 61.63 % accuracy.
- Figure 3 reports that BalancedSubnet gives the best memorization versus accuracy trade-off across layers {2, 4, 8, 16}, training epochs {50, 200, 350, 500} and dataset sizes.
- Assumptions: every method gets an HP sweep and the best run is picked by score M + A (Appendix, HP selection). BalancedSubnet's grid has 3 loss weights on top of the ratio and epoch grid, so it gets 3 times as many trials per ratio as Subnet.
- The authors release per-setting best-run results in `figs/csv/math_bd_localization.csv` (3098 data rows) and per-run rows in `figs/csv/toy_loc_avg.csv` (MIT repository, commit dea3ee03).

## Reproducible here

- Released-output replay: Table 1 backdoor rows can be recomputed from the released CSVs with pandas in seconds, no torch needed.
- A secondary analysis of the released rows across all 4 training epochs, 2 tasks (mult, increment), 4 depths and 3 seeds also needs no retraining.
- Retraining TinyMem and rerunning the unlearning sweep needs torch 2.3.0 on Python 3.10 and an unmeasured amount of CPU time; not in this stage's budget.

## Weakness

- The paper reports that BalancedSubnet beats Subnet on accuracy but does not test whether that gap depends on how long the model was trained before unlearning. If the clean-loss term matters because memorized and general weights become shared over training, the Subnet accuracy loss should grow with training epoch and the BalancedSubnet loss should not. Figure 3 pools epochs into one scatter per setting and gives no per-epoch test.
- Tuning budgets differ (3 loss weights for BalancedSubnet, none for Subnet), so part of the gap may come from more trials.
- Table 1 is a single setting; the released CSV holds 7 other task and depth settings that the tables do not summarize.

## Prior work

- The paper itself compares 17 methods and states the clean-loss term as the reason BalancedSubnet keeps accuracy (Sec 3.3). It does not report an epoch interaction test.
- Later work: not searched (quick depth). The closest paper met in the reading is Chang et al. 2024 (the source of the Pythia memorized data cited in Sec 7), which localizes memorized data but does not test training-time interaction with a clean-loss term.

## Outcomes

- Useful: the BalancedSubnet minus Subnet accuracy gap is larger at training epoch 500 than at epoch 50 on held-out settings, with the 95 % CI above 0, and Subnet's own accuracy falls with epoch while BalancedSubnet's stays within 1 point.
- Tie: the epoch 500 minus epoch 50 change in the gap has a 95 % CI inside plus or minus 4 accuracy points (widened from 2 after the development power check, results/power/).
- Failure: the gap shrinks with epoch (CI below 0), or the runs needed for the endpoint are missing from the released CSV.
