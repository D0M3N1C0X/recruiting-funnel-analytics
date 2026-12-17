"""Section 6: the Eurostat reader, the pinned snapshots, and the windows that must not cross a missing quarter."""
import json

import pandas as pd
import pytest

import config as C
import public_data as P


def test_reader_unpacks_a_hand_made_cube(tmp_path, monkeypatch):
    cube = {"id": ["sex", "geo", "time"], "size": [2, 1, 2],
            "dimension": {"sex": {"category": {"index": {"M": 0, "F": 1}}},
                          "geo": {"category": {"index": {"IT": 0}}},
                          "time": {"category": {"index": {"2025-Q1": 0, "2025-Q2": 1}}}},
            "value": {"0": 10.0, "1": 11.0, "2": 8.0, "3": 9.0}}
    (tmp_path / "toy.json").write_text(json.dumps(cube), encoding="utf-8")
    monkeypatch.setattr(C, "EUROSTAT", tmp_path)
    cells = P.read("toy")
    assert cells[("F", "IT", "2025-Q2")] == 9.0
    assert P._series(cells, "IT", "M") == {"2025-Q1": 10.0, "2025-Q2": 11.0}


def test_snapshots_match_their_pinned_checksums():
    P.verify()


def test_a_changed_snapshot_is_refused(tmp_path, monkeypatch):
    for name in C.PUBLIC_SHA256:
        (tmp_path / f"{name}.json").write_bytes((C.EUROSTAT / f"{name}.json").read_bytes())
    (tmp_path / "une_rt_q.json").write_bytes(b"{}")
    monkeypatch.setattr(C, "EUROSTAT", tmp_path)
    with pytest.raises(SystemExit):
        P.verify()


def test_a_year_window_never_spans_the_missing_quarter():
    t = P.job_finding_ratios("IT")
    assert "2021-Q1" not in t.index
    # the three quarters after the gap have no full year behind them
    assert t.loc[["2021-Q2", "2021-Q3", "2021-Q4"], "ratio_4q"].isna().all()
    assert pd.notna(t.loc["2022-Q1", "ratio_4q"])


def test_section_six_quotes_what_the_functions_return():
    report = (C.REPORTS / "report.md").read_text(encoding="utf-8")
    out = P.run(pd.read_csv(C.ATS))
    g, a, sl = out["gender"], out["age"], out["slack"]
    flagged = g[g["below_quarter"] > 0]
    assert f"{int(flagged['below_quarter'].sum())} of {int(flagged['quarters'].sum())} single quarters" in report
    assert f"EU {a.loc['EU27_2020', 'ratio']:.2f}" in report
    assert f"{sl.loc['ES', 'unemployed_per_vacancy']:.1f} in Spain" in report
    assert (g["ratio"] >= C.FOUR_FIFTHS).all()          # the text says "none below four-fifths"
