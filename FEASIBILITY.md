# FEASIBILITY

Checked 2026-12-01 on this laptop (macOS 26, Apple silicon, CPU only).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 (uv managed).
- numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, pytest 8.3.5; lockfile `environment/uv.lock` (12 packages resolved).

## Install commands actually used

```
cd environment
uv lock --python 3.13
uv sync --python 3.13
```

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| msakarvadia/memorization | commit dea3ee032dfc7e6f59bd4b0570fc719488587158 (MIT) | git commit |
| figs/csv/math_bd_localization.csv | same commit | 6f0a312b8d370e055960d0df7d7ced37ab657bdb2e4f8ea3ab2bbd48eb62ebe7 |
| figs/csv/toy_loc_avg.csv | same commit | 0ee6e5a10e28b80cc20cc0e05a53623add606768902f379de87f9ef35463b0be |
| Paper PDF arXiv 2410.02159v3 | private/paper/paper.pdf | 559e921589b47d4f3694bff056254f3d7fbcb23e16430863a9bf00b2ab9e7bbf |

## Preflight results

- Released-output replay of Table 1 (`scripts/replay_table1.py`): runs in under 10 s; 2 attempts, both kept under `results/baseline/`.
- Development power check (`scripts/power_check.py`): under 10 s; 2 attempts kept under `results/power/`.
- Unit tests: 10 of 10 passed (`results/tests-presel.log`).
- Complete evaluation units in the released file: 63 (7 settings x 3 num_3 values x 3 seeds), counted without reading outcomes.

## Not feasible in this stage

- Retraining TinyMem and rerunning the unlearning sweep (torch 2.3.0, Python 3.10, CPU time unmeasured). Command left unrun, see PROTOCOL.md Unrun.
