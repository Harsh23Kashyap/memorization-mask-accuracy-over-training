"""Sealed extension runner: epoch interaction of the BalancedSubnet minus Subnet accuracy gap on the evaluation cohort."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from prt import integrity  # noqa: E402
from src import analysis as A  # noqa: E402

COHORT_N = 58
COHORT_SEED = 20261201
MARGIN = 4.0
DISCORDANT_FLOOR = 10
OUT_DIR = os.path.join(PKG, "results", "extension")


def select_cohort(units, n=COHORT_N, seed=COHORT_SEED):
    order = units.sort_values(A.UNIT).reset_index(drop=True)
    if len(order) < n:
        raise RuntimeError(f"only {len(order)} complete evaluation units, cohort rule needs {n}")
    idx = np.random.default_rng(seed).choice(len(order), size=n, replace=False)
    return order.iloc[np.sort(idx)].reset_index(drop=True)


def analyse(cohort):
    m, lo, hi = A.mean_ci(cohort.delta)
    sm, slo, shi = A.mean_ci(cohort.subnet_change)
    bm, blo, bhi = A.mean_ci(cohort.balanced_change)
    pos, neg = int((cohort.delta > 0).sum()), int((cohort.delta < 0).sum())
    sign_p = float(stats.binomtest(pos, pos + neg, 0.5).pvalue) if pos + neg else float("nan")
    verdict = A.classify(lo, hi, MARGIN)
    if pos + neg < DISCORDANT_FLOOR:
        verdict = "inconclusive"
    mechanism = bool(shi < 0 and -1.0 <= bm <= 1.0)
    return {
        "n_units": int(len(cohort)),
        "primary": {"mean_delta": m, "ci95": [lo, hi], "verdict": verdict},
        "mechanism_check": {"subnet_change_mean": sm, "subnet_change_ci95": [slo, shi],
                            "balanced_change_mean": bm, "balanced_change_ci95": [blo, bhi], "holds": mechanism},
        "secondary": {"sign_test": {"positive": pos, "negative": neg, "p": sign_p},
                      "per_setting_mean_delta": {f"{k[0]}-{int(k[1])}": float(v) for k, v in
                                                 cohort.groupby(["data_name", "n_layers"]).delta.mean().items()}},
    }


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        raise SystemExit(f"seal check failed: {problems}")
    best = A.load_best()
    units = A.unit_deltas(best[~A.is_dev(best)])
    cohort = select_cohort(units)
    result = analyse(cohort)
    result.update({"evidence": "actual local execution", "ran_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                   "input_sha256": A.SHA256[A.BEST_CSV]})
    os.makedirs(OUT_DIR, exist_ok=True)
    with integrity.open_new(os.path.join(OUT_DIR, "cohort.csv")) as f:
        cohort.to_csv(f, index=False)
    with integrity.open_new(os.path.join(OUT_DIR, "primary.json")) as f:
        json.dump(result, f, indent=1)
    integrity.append_progress(os.path.join(OUT_DIR, "progress.jsonl"), {"step": "done", "verdict": result["primary"]["verdict"]})
    print(json.dumps(result["primary"]))


if __name__ == "__main__":
    main()
