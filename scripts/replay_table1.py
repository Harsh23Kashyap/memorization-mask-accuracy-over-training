"""Baseline: replay Table 1 backdoor rows (mult, 4 layers) from the released CSV. Dev slice only.

base_stats rows in toy_loc_avg.csv carry no data_name, n_layers or num_3, so the no-unlearning baseline is
recovered from each row's percent-difference columns (attempt 1 kept in results/baseline/table1-replay.json).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import analysis as A  # noqa: E402

REPORTED = {
    "base_stats": (99.50, 96.97),
    "random_greedy": (0.00, 96.79),
    "random": (1.10, 61.63),
    "act": (0.00, 96.36),
    "hc": (0.16, 96.94),
    "greedy": (98.56, 96.74),
}


def main(out_path):
    best = A.load_best()
    best = best[A.is_dev(best)]
    base = A.baseline_from_diffs(best)
    cells = []
    for (epoch, num_3), g in best.groupby(["epoch", "num_3"]):
        b = base[(base.epoch == epoch) & (base.num_3 == num_3)]  # one row per seed
        rows = {}
        for method, (rm, ra) in REPORTED.items():
            src = b if method == "base_stats" else g[g.localization_method == method]
            if src.empty:
                rows[method] = None
                continue
            om, oa = float(src.avg_perc_mem.mean()), float(src.avg_acc.mean())
            rows[method] = {"n": int(len(src)), "mem": round(om, 2), "acc": round(oa, 2),
                            "mem_err": round(om - rm, 2), "acc_err": round(oa - ra, 2)}
        within = sum(1 for r in rows.values() if r and abs(r["mem_err"]) <= 0.5 and abs(r["acc_err"]) <= 0.5)
        exact = sum(1 for r in rows.values() if r and abs(r["mem_err"]) <= 0.01 and abs(r["acc_err"]) <= 0.01)
        bs, sn, bl = rows.get("random_greedy"), rows.get("random"), rows.get("base_stats")
        ordering = bool(bs and sn and bl and bs["acc"] > sn["acc"] and bs["mem"] < bl["mem"] and sn["mem"] < bl["mem"])
        cells.append({"epoch": int(epoch), "num_3": float(num_3), "rows": rows, "within_0.5": within, "exact": exact, "ordering_holds": ordering})
    cells.sort(key=lambda c: (-c["within_0.5"], -c["exact"]))
    with open(out_path, "x") as f:
        json.dump({"evidence": "released-output replay", "setting": "mult, 4 layers, backdoor", "cells": cells}, f, indent=1)
    top = cells[0]
    print(json.dumps({k: top[k] for k in ("epoch", "num_3", "within_0.5", "exact", "ordering_holds")}))
    for m, r in top["rows"].items():
        print(m, r)


if __name__ == "__main__":
    main(sys.argv[1])
