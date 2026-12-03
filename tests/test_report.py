import config as C


def test_report_states_the_gap_found_and_no_invented_one():
    text = (C.REPORTS / "report.md").read_text(encoding="utf-8")
    assert "**Gap: 50+, CV screen.**" in text
    assert text.count("**Gap:") == 1
    assert "Annex III, point 4(a)" in text
