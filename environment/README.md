# Environment

Analysis environment for the released-output replay and the sealed extension. No torch: nothing here trains or runs a model.

Fresh machine (macOS or Linux, uv 0.11 or later):

```
cd environment
uv sync --python 3.13 --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv.lock` pins numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, pytest 8.3.5 and their dependencies (12 packages). `--frozen` installs exactly the lockfile.

Inputs: clone https://github.com/msakarvadia/memorization at commit dea3ee032dfc7e6f59bd4b0570fc719488587158 into `private/upstream/memorization`. `src/analysis.py` refuses to run if the two CSV hashes differ from those listed in FEASIBILITY.md.

The toolkit import in `scripts/run_extension.py` expects this package to sit at `projects/<slug>/` beside `toolkit/`.

Retraining TinyMem (not done here) would need the upstream Python 3.10 and torch 2.3.0 stack from `private/upstream/memorization/requirements.txt`.
