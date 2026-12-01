"""Analysis of the released TinyMem unlearning results (msakarvadia/memorization, commit dea3ee03, MIT)."""
import hashlib
import math
import os

import numpy as np
import pandas as pd
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_DIR = os.path.join(PKG, "private", "upstream", "memorization", "figs", "csv")
BEST_CSV = os.path.join(CSV_DIR, "math_bd_localization.csv")
RUNS_CSV = os.path.join(CSV_DIR, "toy_loc_avg.csv")
SHA256 = {
    BEST_CSV: "6f0a312b8d370e055960d0df7d7ced37ab657bdb2e4f8ea3ab2bbd48eb62ebe7",
    RUNS_CSV: "0ee6e5a10e28b80cc20cc0e05a53623add606768902f379de87f9ef35463b0be",
}

BALANCED, SUBNET = "random_greedy", "random"
EARLY, LATE = 50, 500
UNIT = ["data_name", "n_layers", "num_3", "seed"]
DEV = {"data_name": "mult", "n_layers": 4.0}


def verify_input(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    if h.hexdigest() != SHA256[path]:
        raise RuntimeError(f"input hash mismatch: {path}")


def load_best(path=BEST_CSV, check=True):
    if check:
        verify_input(path)
    return pd.read_csv(path)


def baseline_from_diffs(df):
    """Recover the pre-unlearning model's mem and acc per (epoch, num_3, seed) from x_perc_diff = (x - base) / base * 100."""
    rows = []
    for key, g in df.groupby(["epoch", "num_3", "seed"]):
        rec = dict(zip(["epoch", "num_3", "seed"], key))
        for col, diff in (("avg_perc_mem", "avg_perc_mem_perc_diff"), ("avg_acc", "avg_acc_perc_diff")):
            f = 1 + g[diff] / 100
            ok = f.abs() > 1e-6
            vals = g.loc[ok, col] / f[ok]
            rec[col] = float(vals.median()) if len(vals) else float("nan")
        rows.append(rec)
    return pd.DataFrame(rows)


def is_dev(df):
    return (df.data_name == DEV["data_name"]) & (df.n_layers == DEV["n_layers"])


def unit_deltas(df):
    """One row per unit: gap = BalancedSubnet acc minus Subnet acc, at EARLY and LATE epoch; delta = late gap minus early gap."""
    sub = df[df.localization_method.isin([BALANCED, SUBNET]) & df.epoch.isin([EARLY, LATE])]
    piv = sub.pivot_table(index=UNIT, columns=["localization_method", "epoch"], values="avg_acc", aggfunc="first")
    need = [(m, e) for m in (BALANCED, SUBNET) for e in (EARLY, LATE)]
    piv = piv.reindex(columns=pd.MultiIndex.from_tuples(need)).dropna()
    out = pd.DataFrame(index=piv.index)
    out["gap_early"] = piv[(BALANCED, EARLY)] - piv[(SUBNET, EARLY)]
    out["gap_late"] = piv[(BALANCED, LATE)] - piv[(SUBNET, LATE)]
    out["delta"] = out.gap_late - out.gap_early
    out["subnet_change"] = piv[(SUBNET, LATE)] - piv[(SUBNET, EARLY)]
    out["balanced_change"] = piv[(BALANCED, LATE)] - piv[(BALANCED, EARLY)]
    return out.reset_index()


def mean_ci(x, level=0.95):
    x = np.asarray(x, dtype=float)
    n = len(x)
    m = float(x.mean())
    if n < 2:
        return m, float("nan"), float("nan")
    half = float(stats.t.ppf(0.5 + level / 2, n - 1) * x.std(ddof=1) / math.sqrt(n))
    return m, m - half, m + half


def cohort_size(sd, half_width, z=1.96, floor=10):
    """Smallest n whose normal-approximation 95 % CI half-width is at most half_width, never below floor."""
    return max(floor, math.ceil((z * sd / half_width) ** 2))


def classify(lo, hi, margin):
    if lo > 0:
        return "supported"
    if hi < 0:
        return "refuted"
    if lo >= -margin and hi <= margin:
        return "tie"
    return "inconclusive"
