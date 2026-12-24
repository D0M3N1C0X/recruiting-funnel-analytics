import re

import pandas as pd

import config as C


def _leaves(x) -> int:
    if isinstance(x, dict):
        return sum(_leaves(v) for v in x.values())
    if isinstance(x, list):
        return sum(_leaves(v) for v in x)
    return 1


def test_readme_engine_counts_match():
    import json

    import openpyxl

    import build_workbook
    readme = (C.ROOT / "README.md").read_text(encoding="utf-8")
    v = json.loads((C.ROOT / "tests" / "fixtures" / "tool_vectors.json").read_text(encoding="utf-8"))
    values = sum(_leaves(c["expected"]) for c in v["cases"])
    assert f"compares {values:,} values" in readme
    words = {5: "five"}
    assert f"recomputes {words[len(v['cases'])]} slices" in readme
    rec = openpyxl.load_workbook(build_workbook.OUTPUT)["Reconciliation"]
    n = sum(1 for r in range(7, rec.max_row + 1) if rec[f"B{r}"].value)
    assert f"{n} results are reconciled" in readme


def test_readme_figures_match_the_report():
    readme = (C.ROOT / "README.md").read_text(encoding="utf-8")
    report = (C.REPORTS / "report.md").read_text(encoding="utf-8")
    st = pd.read_csv(C.REPORTS / "funnel_stages.csv").set_index("stage")
    assert f"{100 * st.loc['Interview', 'pass_rate']:.1f}%" in readme
    apps = pd.read_csv(C.ATS)
    derived = {"3.12", "3.13", "3.14",                   # Python versions
               "30,000",                                  # the invented companies, tested in test_interview_check.py
               "4,000",                                   # the organisation's size, as hr-people-analytics states it
               f"{len(apps) - (apps['outcome'] == 'Hired').sum():,}"}      # candidates who were not hired
    data_readme = (C.ROOT / "data" / "README.md").read_text(encoding="utf-8")
    for figure in re.findall(r"€[\d,]+|\b\d{1,3}(?:,\d{3})+\b|\b\d+\.\d+\b", readme):
        if f"compares {figure} values" in readme:
            continue                                     # the JavaScript check's count, tested above
        assert figure in report or figure in data_readme or figure in derived, figure


def test_readme_false_alarm_figures_match():
    readme = (C.ROOT / "README.md").read_text(encoding="utf-8")
    fa = pd.read_csv(C.REPORTS / "robustness_false_alarms.csv").iloc[0]
    assert f"({100 * fa.screen_gap:.1f}%, against 5% promised" in readme
    assert f"four-fifths rule alone, {100 * fa.four_fifths_alone:.1f}%" in readme
