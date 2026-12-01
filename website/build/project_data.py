"""Write public/data.json from validated results only. Fails if a validation did not pass, an input hash changed or a shown value is not in claims.json."""
import csv
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
COHORT = "results/extension/cohort.csv"
PRIMARY = "results/extension/primary.json"
ORDER = ["increment-2", "increment-4", "increment-8", "increment-16", "mult-2", "mult-8", "mult-16"]
TASK = {"increment": "Increment math", "mult": "Multiplicative math"}
FIELDS = ("gap_early", "gap_late", "delta", "subnet_change", "balanced_change")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def signed(x):
    """Two decimals with a true minus sign (U+2212) for negatives."""
    body = f"{abs(x):.2f}"
    return ("\u2212" if x < 0 and body != "0.00" else "") + body


def bare(s):
    return s.lstrip("\u2212")


def unit_rows():
    rows = []
    with open(os.path.join(PKG, COHORT)) as f:
        for r in csv.DictReader(f):
            layers, num3, seed = int(float(r["n_layers"])), int(float(r["num_3"])), int(float(r["seed"]))
            setting = f"{r['data_name']}-{layers}"
            uid = f"{setting}-{num3}-s{seed}"
            vals = {k: float(r[k]) for k in FIELDS}
            rows.append({"id": uid, "setting": setting, "task": r["data_name"], "layers": layers, "num_3": num3, "seed": seed,
                         **vals, "display": {k: signed(v) for k, v in vals.items()} | {"num_3": str(num3), "seed": str(seed), "layers": str(layers)}})
    return rows


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    backed = {v for c in claims for v in c["display_values"]}
    units = unit_rows()
    for u in units:
        missing = [v for v in u["display"].values() if bare(v) not in backed]
        assert not missing, f"{u['id']}: {missing} not in claims.json display_values"
    per = load(PRIMARY)["secondary"]["per_setting_mean_delta"]
    settings = []
    for key in ORDER:
        task, layers = key.split("-")
        mean = signed(per[key])
        assert bare(mean) in backed, f"{key} mean {mean} not in claims.json"
        n = sum(1 for u in units if u["setting"] == key)
        settings.append({"key": key, "label": f"{TASK[task]}, {layers} layers", "n": n, "mean_delta": per[key], "display": {"mean_delta": mean, "n": str(n)}})
    data = {"schema": 1, "package_version": "1.0.0", "cohort": COHORT, "cohort_sha256": sha256(os.path.join(PKG, COHORT)),
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims], "settings": settings, "units": units}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print("wrote", os.path.relpath(OUT, PKG), len(data["units"]), "units")


if __name__ == "__main__":
    main()
