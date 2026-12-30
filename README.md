# Mask unlearning accuracy over training: a study of released memorization results

An independent study of "Mitigating Memorization in Language Models" (ICLR 2025, arXiv 2410.02159v3); not affiliated with or endorsed by its authors.

## Open the study

- [Interactive unit bench](https://harsh23kashyap.github.io/memorization-mask-accuracy-over-training/)
- [Source repository](https://github.com/Harsh23Kashyap/memorization-mask-accuracy-over-training)

## Question

In the authors' released backdoor results, does BalancedSubnet's accuracy lead over Subnet grow between training epoch 50 and 500?

## Finding

Across 58 of 63 eligible units, the lead grew by a mean of 10.65 points (95 % CI 4.98 to 16.33). The control, Subnet (the same mask method without the clean-loss term), lost 10.22 points of accuracy over the same span (95 % CI minus 15.97 to minus 4.48), while BalancedSubnet changed by 0.43 points (95 % CI 0.11 to 0.75). Only 33 of 58 units moved in the positive direction (sign test p = 0.36), and multiplicative math with 2 layers went the other way (minus 3.49 points).

## What was reproduced, extended and built

- Reproduced: Table 1 backdoor rows replayed from the released CSV. 4 of 6 rows matched within 0.5 points; Subnet accuracy (71.41 % against 61.63 %) and Greedy memorization (67.88 % against 98.56 %) did not (BASELINE_FIDELITY.md). Label: released-output replay.
- Extended and measured: the sealed epoch 50 to 500 comparison in PROTOCOL.md, run once. Label: actual local execution.
- The application (website/): a unit bench that shows each of the 58 units, its gap at both epochs and its Delta, with a case-note export and a checker.

## Run it

```
cd environment && uv sync --python 3.13 --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_extension.py results/extension results/my-validation.json
environment/.venv/bin/python scripts/rerun_clean.py rerun-2
cd website && npm ci && npm run build && npm run check && npm run preview
```

The analysis needs the upstream repository https://github.com/msakarvadia/memorization at commit dea3ee032dfc7e6f59bd4b0570fc719488587158 cloned into `private/upstream/memorization` (environment/README.md). The runner and the rerun import the toolkit from `../../toolkit`.

## Evidence labels

Primary and per-setting results: actual local execution. Validator: separately implemented local validation (20 of 20 checks, 6 of 6 planted corruptions rejected). Rerun: clean rerun (0 differences at 1e-9). Equal-budget retraining: unrun. Nothing is labelled fresh reproduced.

## Limits

The released rows are best runs after hyperparameter selection, and BalancedSubnet searched 3 loss weights while Subnet did not, so the change mixes the method with selection. No model was retrained.

## Licenses and credits

Our code: MIT (LICENSE). Data: the authors' released CSV, MIT, Copyright (c) 2024 Mansi Sakarvadia. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.
