# Exposure ledger

Every look at data that could inform the design, in order.

| When (2026-12-01) | What was viewed | Rows | Used for |
|---|---|---|---|
| Stage 4 exploration | Column names and per-method row counts of math_bd_localization.csv | all 3098 | choosing the analysis unit |
| Stage 4 exploration | Means of avg_perc_mem and avg_acc per (epoch, num_3) for random, random_greedy, act, hc, greedy at mult, 4 layers | 180 of 3098 | locating the Table 1 cell; this setting is the development slice |
| Stage 4 exploration | Counts of (ratio, epochs, loss_weighting) among random_greedy rows, all settings; no outcome columns | random_greedy rows only | confirming the loss-weight grid |
| Stage 4 exploration | Row counts per (data_name, backdoor, n_layers) in toy_loc_avg.csv | all 2398 | finding base_stats rows |
| Stage 6 baseline replay | Table 1 cells, mult 4 layers only (scripts/replay_table1.py) | dev slice | BASELINE_FIDELITY Verdict |
| Stage 7 power check | Delta per unit on the dev slice (mult, 4 layers) only (scripts/power_check.py) | dev slice | cohort size |

No rows from the evaluation cohort (all settings other than mult with 4 layers) were summarized by method before the seal.
