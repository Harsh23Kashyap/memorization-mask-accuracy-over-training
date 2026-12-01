"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import csv
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
FIELDS = ("gap_early", "gap_late", "delta", "subnet_change", "balanced_change")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    if hashlib.sha256(open(os.path.join(PKG, data["cohort"]), "rb").read()).hexdigest() != data["cohort_sha256"]:
        problems.append("cohort sha256 differs")
    rows = list(csv.DictReader(open(os.path.join(PKG, data["cohort"]))))
    if len(rows) != len(data["units"]):
        problems.append(f"{len(data['units'])} units projected, cohort has {len(rows)}")
    for r, u in zip(rows, data["units"]):
        key = (r["data_name"], int(float(r["n_layers"])), int(float(r["num_3"])), int(float(r["seed"])))
        if key != (u["task"], u["layers"], u["num_3"], u["seed"]):
            problems.append(f"unit {u['id']} key differs from cohort row")
        for k in FIELDS:
            if float(r[k]) != u[k]:
                problems.append(f"unit {u['id']} {k} differs")
            body = f"{abs(float(r[k])):.2f}"
            want = ("\u2212" if float(r[k]) < 0 and body != "0.00" else "") + body
            if u["display"][k] != want:
                problems.append(f"unit {u['id']} display {k} differs")
    per = json.load(open(os.path.join(PKG, "results/extension/primary.json")))["secondary"]["per_setting_mean_delta"]
    for s in data["settings"]:
        if per[s["key"]] != s["mean_delta"]:
            problems.append(f"setting {s['key']} mean differs")
        if s["n"] != sum(1 for u in data["units"] if u["setting"] == s["key"]):
            problems.append(f"setting {s['key']} count differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", len(data["units"]), "units", len(data["settings"]), "settings")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
