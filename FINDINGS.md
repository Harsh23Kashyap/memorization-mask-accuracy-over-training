# Findings

## Primary result

Across 58 of 63 eligible units in the authors' released backdoor results, BalancedSubnet's accuracy lead over Subnet grew by a mean of 10.65 points from training epoch 50 to 500 (95 % CI 4.98 to 16.33). The sealed target was a CI lower bound above 0, so the verdict is "supported". Label: actual local execution (results/extension/primary.json).

## Control beside it

Subnet is the control: the same mask-learning method without the clean-loss term, picked by the same selection rule. Over the same span Subnet's accuracy fell by a mean of 10.22 points (95 % CI minus 15.97 to minus 4.48), while BalancedSubnet's changed by 0.43 points (95 % CI 0.11 to 0.75). The gap grows because Subnet loses accuracy, not because BalancedSubnet gains it.

## Checks

- A separately written validator recomputed the result from the raw CSV. It passed 20 of 20 checks and rejected 6 of 6 planted corruptions. Label: separately implemented local validation (results/extension-validation.json).
- A clean rerun matched every compared field to 1e-9, with 0 differences, and cohort.csv was byte identical. Label: clean rerun (results/rerun.json).

## What failed or went the other way

- Only 33 of 58 units had a positive change (25 negative, sign test p = 0.36). A minority of units with large changes carries the mean.
- Multiplicative math with 2 layers went the other way, with a mean of minus 3.49 points. The other 6 of 7 settings had positive means, from 9.29 to 18.31 points.
- Replaying Table 1 from the released CSV matched 4 of 6 rows within 0.5 points. Subnet accuracy came out at 71.41 % against the reported 61.63 %, and Greedy memorization at 67.88 % against the reported 98.56 % (BASELINE_FIDELITY.md).

## Limits

- The released rows are the authors' best runs after hyperparameter selection. BalancedSubnet searched 3 loss weights and Subnet did not, so the change mixes the method effect with selection.
- No model was retrained. The result covers the authors' released numbers only and is not labelled fresh reproduced.
- The paper does not test this question, so nothing here contradicts it.

## Unrun

- Equal-budget retraining (IDEAS candidate 2). It needs a Python 3.10 environment with torch 2.3.0 and a timed CPU preflight of `python src/memorization_in_toy_models.py --help` in the upstream repo. Not attempted.
