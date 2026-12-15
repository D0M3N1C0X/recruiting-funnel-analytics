import math

import numpy as np
import pandas as pd

import config as C
import generate_scores
import validity


def test_case2_closed_forms():
    assert validity.case2(0.3, 1.0) == 0.3                       # nothing restricted, nothing to correct
    # r = 0.3, u = 0.5: (0.6) / sqrt(1 + 0.09 * 3) = 0.6 / sqrt(1.27)
    assert math.isclose(validity.case2(0.3, 0.5), 0.6 / math.sqrt(1.27))
    assert validity.case2(0.0, 0.4) == 0.0                       # no relation stays no relation


def test_case2_recovers_the_pool_correlation_when_selection_is_on_the_score():
    rng = np.random.default_rng(1)
    r, n, c = 0.42, 400_000, 0.2
    t = rng.standard_normal(n)
    s = r * t + math.sqrt(1 - r * r) * rng.standard_normal(n)
    kept = s > c
    naive = np.corrcoef(s[kept], t[kept])[0, 1]
    u = s[kept].std(ddof=1) / s.std(ddof=1)
    assert naive < r - 0.1                                       # the trap is real
    assert abs(validity.case2(naive, u) - r) < 0.01              # and the correction closes it


def test_selected_moments_match_a_simulation():
    rng = np.random.default_rng(2)
    r, c = 0.42, 0.1
    t = rng.standard_normal(400_000)
    s = r * t + math.sqrt(1 - r * r) * rng.standard_normal(len(t))
    mu, sd = generate_scores.selected_moments(r, c)
    assert abs(t[s > c].mean() - mu) < 0.01
    assert abs(t[s > c].std() - sd) < 0.01


def test_scores_file_is_the_seeded_draw_and_follows_the_funnel(apps):
    scores = pd.read_csv(C.SCORES)
    emp = pd.read_csv(C.SOURCE_EMPLOYEES, dtype={"employee_id": str})
    a = pd.read_csv(C.ATS, dtype={"employee_id": str})
    again = generate_scores.draw(a, emp, C.SCORE_SEED)
    pd.testing.assert_frame_equal(scores, again)
    joined = scores.merge(apps.drop(columns="requisition"), on="application")
    assert (joined["outcome"] != "Withdrew").all()
    assert set(joined["furthest_stage"]) == {"Interview", "Offer", "Hired"}
    assert (joined.groupby("requisition")["format"].nunique() == 1).all()
    assert (joined.groupby("requisition")["outcome"].apply(lambda o: (o == "Hired").sum()) == 1).all()
    passed = joined["outcome"].isin(generate_scores.PASSED)
    assert joined.loc[passed, "score"].mean() > joined.loc[~passed, "score"].mean() + 1
    assert joined["score"].between(1, 5).all()
    unstructured = joined[joined["format"] == "Unstructured"]["score"]
    assert (unstructured == unstructured.round()).all()
    assert 0.45 < (joined["format"] == "Structured").mean() < 0.55


def test_redraws_show_the_correction_and_the_ranking():
    rs = pd.read_csv(C.REPORTS / "validity_redraws_summary.csv").set_index("format")
    for f in validity.FORMATS:
        truth = C.PLANTED_VALIDITY[f]
        assert abs(rs.loc[f, "corrected_mean"] - truth) < abs(rs.loc[f, "naive_mean"] - truth)
    s = rs.loc["Structured"]
    assert s["corrected_p05"] < C.PLANTED_VALIDITY["Structured"] < s["corrected_p95"]
    assert rs.loc["Difference", "structured_ahead"] > 0.95
    assert len(pd.read_csv(C.REPORTS / "validity_redraws.csv")) == 2 * C.REDRAWS


def test_nothing_unplanted_is_found():
    dp = pd.read_csv(C.REPORTS / "validity_differential_prediction.csv")
    assert set(dp["reading"]) <= {"one line fits both", "too few hires to test"}
    gaps = pd.read_csv(C.REPORTS / "validity_score_gaps.csv")
    assert ((gaps["low"] < 0) & (gaps["high"] > 0)).all()


def test_utility_arithmetic():
    ut = pd.read_csv(C.REPORTS / "validity_utility.csv").iloc[0]
    assert math.isclose(ut.value_per_hire_year, ut.validity_gain * ut.sdy * ut.zbar, rel_tol=1e-3)
    assert math.isclose(ut.breakeven_gain * ut.sdy * ut.zbar, ut.cost_per_hire, rel_tol=1e-3)
    assert math.isclose(ut.sdy, C.SDY_SHARE * ut.mean_base, rel_tol=1e-3)


def test_report_states_the_planted_truth():
    report = (C.REPORTS / "report.md").read_text(encoding="utf-8")
    assert "## 5. Does the interview pick people who do the job well?" in report
    v = pd.read_csv(C.REPORTS / "validity.csv").set_index("format")
    assert f"**{v.loc['Structured', 'corrected']:.2f} against {v.loc['Unstructured', 'corrected']:.2f}**" in report
    assert "figures/validity_redraws.svg" in report
    assert (C.REPORTS / "figures" / "validity_redraws.svg").exists()
