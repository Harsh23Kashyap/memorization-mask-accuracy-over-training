"""Check a case note exported from the unit bench against the site's data.json. Exit 0 only if every field matches."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def check(note, data):
    problems = []
    if note.get("kind") != "case-note":
        problems.append("kind is not case-note")
    for key in ("data_sha256", "package_version", "cohort", "cohort_sha256"):
        if note.get(key) != data[key]:
            problems.append(f"{key} does not match data.json")
    known = {c["id"] for c in data["claims"]}
    ids = note.get("claim_ids") or []
    if not ids or any(i not in known for i in ids):
        problems.append(f"claim_ids {ids} are empty or unknown")
    units = {u["id"]: u for u in data["units"]}
    for part in ("unit", "compare"):
        entry = note.get(part) or {}
        src = units.get(entry.get("id"))
        if not src:
            problems.append(f"{part}: no such unit {entry.get('id')!r}")
            continue
        for k, v in src["display"].items():
            if entry.get(k) != v:
                problems.append(f"{part}.{k} is {entry.get(k)!r}, data.json has {v!r}")
    if note.get("unit", {}).get("id") == note.get("compare", {}).get("id"):
        problems.append("unit and compare are the same unit")
    return problems


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: check_export.py <case-note.json>")
    path = next((p for p in CANDIDATES if os.path.exists(p)), None)
    if not path:
        sys.exit("data.json not found; run npm run build in website/ first")
    data = json.load(open(path, encoding="utf-8"))
    note = json.load(open(sys.argv[1], encoding="utf-8"))
    problems = check(note, data)
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", note.get("unit", {}).get("id"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
