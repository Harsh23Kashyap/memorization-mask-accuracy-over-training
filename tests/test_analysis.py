import os
import sys

import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "scripts"))
from src import analysis as A  # noqa: E402
import run_extension as R  # noqa: E402


def synthetic(gaps):
    """gaps: {(data, layers, num_3, seed): (bs50, sn50, bs500, sn500)} as accuracies."""
    rows = []
    for (d, L, n3, s), (b50, s50, b500, s500) in gaps.items():
        for method, epoch, acc in ((A.BALANCED, 50, b50), (A.SUBNET, 50, s50), (A.BALANCED, 500, b500), (A.SUBNET, 500, s500)):
            rows.append({"data_name": d, "n_layers": L, "num_3": n3, "seed": s, "localization_method": method,
                         "epoch": epoch, "avg_acc": acc, "avg_perc_mem": 0.0,
                         "avg_acc_perc_diff": 0.0, "avg_perc_mem_perc_diff": -100.0})
    return pd.DataFrame(rows)


def test_unit_delta_arithmetic():
    df = synthetic({("mult", 2.0, 3000.0, 0.0): (96.0, 95.0, 97.0, 70.0)})
    u = A.unit_deltas(df).iloc[0]
    assert u.gap_early == pytest.approx(1.0)
    assert u.gap_late == pytest.approx(27.0)
    assert u.delta == pytest.approx(26.0)
    assert u.subnet_change == pytest.approx(-25.0)


def test_incomplete_unit_dropped():
    df = synthetic({("mult", 2.0, 3000.0, 0.0): (96.0, 95.0, 97.0, 70.0)})
    df = df[~((df.localization_method == A.SUBNET) & (df.epoch == 500))]
    assert len(A.unit_deltas(df)) == 0


def test_classify():
    assert A.classify(0.5, 3.0, 4.0) == "supported"
    assert A.classify(-3.0, -0.1, 4.0) == "refuted"
    assert A.classify(-3.0, 3.0, 4.0) == "tie"
    assert A.classify(-6.0, 3.0, 4.0) == "inconclusive"


def test_cohort_size():
    assert A.cohort_size(13.55, 3.5) == 58
    assert A.cohort_size(1.0, 3.5) == 10


def test_baseline_from_diffs():
    df = pd.DataFrame({"epoch": [500, 500], "num_3": [3000.0, 3000.0], "seed": [0.0, 0.0],
                       "avg_perc_mem": [0.0, 50.0], "avg_perc_mem_perc_diff": [-100.0, -50.0],
                       "avg_acc": [90.0, 90.0], "avg_acc_perc_diff": [-10.0, -10.0]})
    b = A.baseline_from_diffs(df).iloc[0]
    assert b.avg_perc_mem == pytest.approx(100.0)
    assert b.avg_acc == pytest.approx(100.0)


def test_cohort_rule_refuses_short_cohort():
    units = A.unit_deltas(synthetic({("mult", 2.0, 3000.0, float(s)): (96, 95, 97, 70) for s in range(3)}))
    with pytest.raises(RuntimeError):
        R.select_cohort(units, n=5)


def test_cohort_deterministic():
    gaps = {("increment", 8.0, 3000.0, float(s)): (96, 95, 97, 90 - s) for s in range(20)}
    units = A.unit_deltas(synthetic(gaps))
    a = R.select_cohort(units, n=10)
    b = R.select_cohort(units, n=10)
    assert a.equals(b)


def test_input_hash_guard(tmp_path):
    bad = tmp_path / "x.csv"
    bad.write_text("a\n1\n")
    A.SHA256[str(bad)] = "0" * 64
    with pytest.raises(RuntimeError):
        A.verify_input(str(bad))


def test_runner_refuses_without_valid_seal(monkeypatch):
    monkeypatch.setattr(R.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        R.main()


def test_open_new_refuses_overwrite(tmp_path):
    p = tmp_path / "r.json"
    p.write_text("{}")
    with pytest.raises(FileExistsError):
        R.integrity.open_new(str(p))
