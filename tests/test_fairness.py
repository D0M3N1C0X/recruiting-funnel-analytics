import math

import fairness


def test_holm_matches_hand_computation():
    # sorted 0.01, 0.02, 0.04 -> 0.03, 0.04, 0.04 (step-down, monotone)
    assert [round(x, 10) for x in fairness.holm([0.04, 0.01, 0.02])] == [0.04, 0.03, 0.04]
    assert fairness.holm([0.5, 0.9]) == [1.0, 1.0]


def test_two_proportion_p():
    assert fairness.two_proportion_p(50, 100, 50, 100) == 1.0
    # 60/100 vs 40/100: z = 0.2 / sqrt(0.25 * 0.02) = 2.828
    assert math.isclose(fairness.two_proportion_p(60, 100, 40, 100), 0.004677734981047, rel_tol=1e-9)


def test_decisions_leave_out_withdrawals(apps):
    d = fairness.decisions(apps)
    cv = d[d["stage"] == "CV screen"]
    withdrew_at_cv = ((apps["furthest_stage"] == "CV screen") & (apps["outcome"] == "Withdrew")).sum()
    assert len(cv) == len(apps) - withdrew_at_cv


def test_finds_the_planted_gap_and_nothing_else(apps):
    t = fairness.screen(apps)
    gaps = t[t["verdict"].str.startswith("Gap")]
    assert list(zip(gaps["stage"], gaps["group"], strict=True)) == [("CV screen", "50+")]
    # gender and career break are treated alike when generated: no gap of any kind
    alike = t[t["dimension"].isin(["gender", "career_break"])]
    assert (alike["verdict"] == "No gap").all()


def test_overall_ratio_is_product_of_stage_ratios(apps):
    w = fairness.where_it_opens(apps, "age_band", "50+", "Under 30")
    assert math.isclose(w["cumulative"].iloc[-1], math.prod(w["ratio"]), rel_tol=1e-12)
    assert w.loc[w["ratio"].idxmin(), "stage"] == "CV screen"
