# Substance

## What an expert learns

In the authors' released backdoor results, BalancedSubnet's accuracy lead over Subnet grew by a mean of 10.65 points (95 % CI 4.98 to 16.33, 58 units) between training epoch 50 and 500, because Subnet lost 10.22 points while BalancedSubnet held steady.

## Strongest objection

The rows are the authors' best runs after hyperparameter selection, and BalancedSubnet searched 3 loss weights while Subnet did not. The growing gap could therefore come partly from selection rather than from the clean-loss term itself. Only 33 of 58 units had a positive Delta, and the replay of Table 1 found Subnet accuracy 9.78 points off the reported value. Equal-budget retraining would settle this, and it is unrun.

## Auditor verdict

Accept. The primary result (mean Delta 10.65 points over 58 of 63 eligible units, 95 % CI 4.98 to 16.33) traces to results/extension/primary.json, was recomputed by an independent validator (20 of 20 checks, 6 of 6 corruptions rejected) and matched a clean rerun with 0 differences. The objection above is stated on the site and in the email, and the claim is worded as a pattern in released best-run rows, not as a causal effect of the clean-loss term. Not thin: it asks a question the paper does not test and reports the weak sign test (33 of 58) beside the mean. Auditor, stage 17, 2026-12-01.
