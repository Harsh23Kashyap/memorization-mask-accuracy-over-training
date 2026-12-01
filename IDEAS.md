# IDEAS

## Candidates

1. Epoch interaction on released outputs (chosen). Test whether the BalancedSubnet minus Subnet accuracy gap grows between training epoch 50 and epoch 500, on the 7 task and depth settings that Table 1 does not show. Cost: seconds of pandas on released CSVs.
2. Equal tuning budget. Retrain a 2-layer TinyMem backdoor model and run BalancedSubnet with a single fixed loss weight (0.5) against Subnet over the same ratio and epoch grid, to see whether the gap survives once both methods get the same number of trials. Cost: torch 2.3.0 environment plus unmeasured CPU training time; deferred.
3. Loss weight dose response. Within released BalancedSubnet best runs, check whether the selected loss weight shifts toward the clean term (0.7 or 0.9) as training epoch grows. Cost: seconds, but the released file holds only best runs, so selection bias limits it.
4. Context length. The paper fixes TinyMem context at 150 tokens with k = 50 (Appendix A.1). Retrain at a shorter context and check whether backdoor memorization and BalancedSubnet removal change. Cost: retraining; deferred.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Chang et al. 2024 (memorized-data source for the Pythia experiments, Sec 7). The paper under study pools training epochs in Figure 3 and reports no per-epoch interaction test; whether later work does is unknown here.

## Chosen hypothesis

Candidate 1. Mechanism: Subnet's mask is trained only to raise loss on memorized sequences, so when memorized and general computation share weights (expected to increase with longer training), the mask also removes general weights and accuracy falls; BalancedSubnet's clean-loss term penalizes that. Prediction: on held-out settings, the per-unit change Delta = (BalancedSubnet acc minus Subnet acc at epoch 500) minus (the same gap at epoch 50) is positive, with a 95 % CI above 0.

Outcomes that can be told apart:
- Supported: mean Delta > 0 with 95 % CI above 0, and the mechanism check holds (Subnet accuracy at 500 below 50, BalancedSubnet change within 1 point).
- Tie: 95 % CI of mean Delta inside plus or minus 4 points (widened from 2 after the development power check: 2 needed 177 units, 63 exist).
- Refuted: 95 % CI of mean Delta below 0.
- Inconclusive: any other CI, or fewer usable units than the cohort rule requires.
