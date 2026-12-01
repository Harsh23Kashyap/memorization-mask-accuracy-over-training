"""Independent validator for results/extension, built from PROTOCOL.md and the raw released CSV only.

Usage: python validate/validate_extension.py [results_dir] [out_json]
"""
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(PKG, "private", "upstream", "memorization", "figs", "csv", "math_bd_localization.csv")
RAW_SHA = "6f0a312b8d370e055960d0df7d7ced37ab657bdb2e4f8ea3ab2bbd48eb62ebe7"
KEY = ["data_name", "n_layers", "num_3", "seed"]
BAL, SUB = "random_greedy", "random"
N, SEED, MARGIN, FLOOR, TOL = 58, 20261201, 4.0, 10, 1e-9


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def expected_units(raw):
    rows = raw[raw.localization_method.isin([BAL, SUB]) & raw.epoch.isin([50, 500])]
    dup = int(rows.duplicated(KEY + ["localization_method", "epoch"]).sum())
    wide = rows.pivot_table(index=KEY, columns=["localization_method", "epoch"], values="avg_acc", aggfunc="first")
    wide = wide.dropna(subset=[(m, e) for m in (BAL, SUB) for e in (50, 500)]).reset_index()
    wide = wide[~((wide.data_name == "mult") & (wide.n_layers == 4))]
    u = pd.DataFrame({k: wide[k].to_numpy() for k in KEY})
    s50, s500 = wide[(SUB, 50)].to_numpy(), wide[(SUB, 500)].to_numpy()
    b50, b500 = wide[(BAL, 50)].to_numpy(), wide[(BAL, 500)].to_numpy()
    u["gap_early"], u["gap_late"] = b50 - s50, b500 - s500
    u["delta"] = u.gap_late - u.gap_early
    u["subnet_change"], u["balanced_change"] = s500 - s50, b500 - b50
    return u.sort_values(KEY).reset_index(drop=True), dup


def t_ci(x):
    x = np.asarray(x, float)
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(len(x))
    h = stats.t.ppf(0.975, len(x) - 1) * se
    return float(m), float(m - h), float(m + h)


def recompute(cohort):
    m, lo, hi = t_ci(cohort.delta)
    sm, slo, shi = t_ci(cohort.subnet_change)
    bm, blo, bhi = t_ci(cohort.balanced_change)
    pos, neg = int((cohort.delta > 0).sum()), int((cohort.delta < 0).sum())
    if lo > 0:
        verdict = "supported"
    elif hi < 0:
        verdict = "refuted"
    elif lo >= -MARGIN and hi <= MARGIN:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    if pos + neg < FLOOR:
        verdict = "inconclusive"
    per = {f"{d}-{int(L)}": float(cohort[(cohort.data_name == d) & (cohort.n_layers == L)].delta.mean())
           for d, L in sorted({(r.data_name, r.n_layers) for r in cohort.itertuples()})}
    return {"n_units": len(cohort), "mean_delta": m, "ci95": [lo, hi], "verdict": verdict,
            "subnet_change_mean": sm, "subnet_change_ci95": [slo, shi],
            "balanced_change_mean": bm, "balanced_change_ci95": [blo, bhi],
            "holds": bool(shi < 0 and -1.0 <= bm <= 1.0),
            "positive": pos, "negative": neg, "p": float(stats.binomtest(pos, pos + neg, 0.5).pvalue),
            "per_setting": per}


def close(a, b):
    return abs(float(a) - float(b)) <= TOL


def check(cohort, primary, units):
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    add("eligible unit count is 63", len(units) == 63, f"{len(units)} complete eligible units")
    draw = np.sort(np.random.default_rng(SEED).choice(len(units), size=N, replace=False))
    want = units.iloc[draw].reset_index(drop=True)
    add("cohort size is 58", len(cohort) == N, f"{len(cohort)} rows")
    same_keys = len(cohort) == N and all((cohort[k].to_numpy() == want[k].to_numpy()).all() for k in KEY)
    add("cohort membership and order match the sealed draw", same_keys)
    add("no development slice unit in cohort", not ((cohort.data_name == "mult") & (cohort.n_layers == 4)).any())
    add("no duplicate unit in cohort", not cohort.duplicated(KEY).any())
    if same_keys:
        cols = ["gap_early", "gap_late", "delta", "subnet_change", "balanced_change"]
        err = max(float(np.abs(cohort[c].to_numpy() - want[c].to_numpy()).max()) for c in cols)
        add("cohort values match raw CSV", err <= TOL, f"max abs error {err:.3g}")
    ident = np.abs(cohort.delta - (cohort.gap_late - cohort.gap_early)).max()
    add("identity delta = gap_late - gap_early", ident <= TOL, f"{ident:.3g}")
    ident2 = np.abs(cohort.delta - (cohort.balanced_change - cohort.subnet_change)).max()
    add("identity delta = balanced_change - subnet_change", ident2 <= 1e-6, f"{ident2:.3g}")
    r = recompute(cohort)
    p, mc, sec = primary["primary"], primary["mechanism_check"], primary["secondary"]
    add("n_units", primary["n_units"] == r["n_units"])
    add("mean_delta", close(p["mean_delta"], r["mean_delta"]), f"{r['mean_delta']}")
    add("ci95", all(close(a, b) for a, b in zip(p["ci95"], r["ci95"])), f"{r['ci95']}")
    add("verdict", p["verdict"] == r["verdict"], r["verdict"])
    add("mechanism means and CIs", close(mc["subnet_change_mean"], r["subnet_change_mean"])
        and close(mc["balanced_change_mean"], r["balanced_change_mean"])
        and all(close(a, b) for a, b in zip(mc["subnet_change_ci95"] + mc["balanced_change_ci95"],
                                            r["subnet_change_ci95"] + r["balanced_change_ci95"])))
    add("mechanism holds flag", mc["holds"] == r["holds"])
    st = sec["sign_test"]
    add("sign test counts", (st["positive"], st["negative"]) == (r["positive"], r["negative"]),
        f"{r['positive']} positive, {r['negative']} negative of {r['n_units']}")
    add("sign test p", close(st["p"], r["p"]), f"{r['p']}")
    ps = sec["per_setting_mean_delta"]
    add("per-setting means", set(ps) == set(r["per_setting"]) and all(close(ps[k], r["per_setting"][k]) for k in ps))
    add("input hash recorded", primary.get("input_sha256") == RAW_SHA)
    return out, r


def main():
    rdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension")
    out_json = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", "extension-validation.json")
    cpath, ppath = os.path.join(rdir, "cohort.csv"), os.path.join(rdir, "primary.json")
    raw_ok = sha(RAW) == RAW_SHA
    units, dup = expected_units(pd.read_csv(RAW))
    cohort = pd.read_csv(cpath)
    with open(ppath) as f:
        primary = json.load(f)
    checks, r = check(cohort, primary, units)
    checks.insert(0, {"name": "raw CSV sha256", "ok": raw_ok, "detail": RAW_SHA})
    checks.insert(1, {"name": "no duplicate method rows in raw subset", "ok": dup == 0, "detail": f"{dup} duplicates"})

    def rejected(c, p):
        return not all(x["ok"] for x in check(c, p, units)[0])

    rng = np.random.default_rng(0)
    corr = []
    c1 = cohort.iloc[rng.permutation(len(cohort))].reset_index(drop=True)
    corr.append({"name": "reorder cohort rows", "rejected": rejected(c1, primary)})
    c2 = cohort.copy()
    c2.loc[5, "gap_late"] += 0.5
    c2.loc[5, "delta"] += 0.5
    c2.loc[5, "balanced_change"] += 0.5
    corr.append({"name": "score change in one unit (consistent across columns)", "rejected": rejected(c2, primary)})
    spare = units.merge(cohort[KEY], on=KEY, how="left", indicator=True)
    spare = spare[spare._merge == "left_only"].drop(columns="_merge").reset_index(drop=True)
    c3 = pd.concat([cohort.iloc[1:], spare.iloc[:1]]).sort_values(KEY).reset_index(drop=True)
    corr.append({"name": "membership change: swap one cohort unit for an excluded one", "rejected": rejected(c3, primary)})
    c4 = cohort.copy()
    i = 7
    c4.loc[i, ["gap_early", "gap_late", "delta"]] *= -1
    c4.loc[i, ["subnet_change", "balanced_change"]] = c4.loc[i, ["balanced_change", "subnet_change"]].to_numpy()
    corr.append({"name": "label flip: swap Subnet and BalancedSubnet in one unit", "rejected": rejected(c4, primary)})
    p5 = json.loads(json.dumps(primary))
    p5["primary"]["verdict"] = "refuted"
    corr.append({"name": "label flip: verdict changed in primary.json", "rejected": rejected(cohort, p5)})
    p6 = json.loads(json.dumps(primary))
    p6["primary"]["mean_delta"] += 1e-6
    corr.append({"name": "score change: primary mean_delta off by 1e-6", "rejected": rejected(cohort, p6)})

    rel = lambda p: os.path.relpath(p, PKG)
    rec = {"validator": rel(os.path.abspath(__file__)), "label": "separately implemented local validation",
           "inputs": {rel(cpath): sha(cpath), rel(ppath): sha(ppath), rel(RAW): sha(RAW)},
           "passed": all(c["ok"] for c in checks) and all(c["rejected"] for c in corr),
           "checks": checks, "corruption_tests": corr,
           "recomputed": {"primary_endpoint": r["mean_delta"], "ci95": r["ci95"], "verdict": r["verdict"],
                          "n_units": r["n_units"], "sign_test": [r["positive"], r["negative"], r["p"]]}}
    with open(out_json, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "not_rejected": [c["name"] for c in corr if not c["rejected"]]}))


if __name__ == "__main__":
    main()
