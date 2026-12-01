"""Discriminating-power check on the development slice (mult, 4 layers) only."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import analysis as A  # noqa: E402

HALF_WIDTH = 3.5  # design change after dev-power.json: 2.0 needed 177 units, 63 exist


def main(out_path):
    best = A.load_best()
    dev = A.unit_deltas(best[A.is_dev(best)])
    sd = float(dev.delta.std(ddof=1))
    m, lo, hi = A.mean_ci(dev.delta)
    n_eval = len(A.unit_deltas(best[~A.is_dev(best)]))  # count of complete units only; no outcome is read
    need = A.cohort_size(sd, HALF_WIDTH)
    rec = {"dev_units": int(len(dev)), "dev_delta_mean": round(m, 3), "dev_delta_ci95": [round(lo, 3), round(hi, 3)],
           "dev_delta_sd": round(sd, 3), "half_width_target": HALF_WIDTH, "cohort_needed": need,
           "eval_units_available": n_eval, "feasible": need <= n_eval,
           "dev_subnet_change_mean": round(float(dev.subnet_change.mean()), 3),
           "dev_balanced_change_mean": round(float(dev.balanced_change.mean()), 3)}
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec))


if __name__ == "__main__":
    main(sys.argv[1])
