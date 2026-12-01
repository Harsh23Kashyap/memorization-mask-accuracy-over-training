# validate

`validate_extension.py [results_dir] [out_json]`: separately written validator. It reads PROTOCOL.md rules and the raw CSV, imports no producer module, recomputes the primary result to 1e-9 and runs 6 planted corruptions. Default inputs are `results/extension` and `results/extension-validation.json`; pass a new output path rather than overwrite the first record.
