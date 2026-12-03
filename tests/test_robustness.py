import math

import robustness
import sources


def test_only_the_planted_gap_survives_stratification(apps):
    s = robustness.stratified(apps)
    kept = s[s["survives"]]
    assert list(zip(kept["stage"], kept["group"], strict=True)) == [("CV screen", "50+")]
    # within department and level the odds ratio barely moves: the gap is not about where people applied
    row = kept.iloc[0]
    assert abs(row["mh_odds_ratio"] - row["crude_odds_ratio"]) < 0.05


def test_cmh_finds_nothing_when_groups_are_alike():
    import pandas as pd
    rows = [{"department": d, "level": "L1", "g": g, "passed": int(i % 2 == 0)}
            for d in ("A", "B") for g in ("x", "y") for i in range(40)]
    m = robustness.cmh(pd.DataFrame(rows), "g", "x", "y")
    assert m["strata"] == 2 and math.isclose(m["mh_odds_ratio"], 1.0) and m["p"] > 0.9


def test_detectable_ratio_shrinks_with_sample_size():
    small = robustness.detectable_ratio(50, 5000, 0.3, 0.05 / 12)
    large = robustness.detectable_ratio(5000, 5000, 0.3, 0.05 / 12)
    assert large > small                     # more data: closer to 1, i.e. smaller gaps are visible
    assert 0.85 < large < 1
    assert math.isnan(robustness.detectable_ratio(5, 20, 0.3, 0.05 / 12))


def test_power_table_marks_the_thin_comparisons(apps):
    p = robustness.power_table(apps)
    thin = p[p["reading"] == "could not see even a large gap"]
    assert set(zip(thin["stage"], thin["group"], strict=True)) == {
        ("Phone screen", "50+"), ("Interview", "Under 30"), ("Interview", "30-49")}


def test_screen_keeps_its_false_alarm_promise(apps):
    fa = robustness.false_alarms(apps, shuffles=20)
    assert fa["screen_gap"] <= 0.10          # 5% promised; 20 shuffles leave room for chance
    assert fa["four_fifths_alone"] > fa["screen_gap"]


def test_channel_horizon_is_longer_for_small_channels(apps):
    h = robustness.channel_horizon(sources.quality(apps)).set_index("source")
    assert h["years_of_hiring"].idxmax() in {"Referral", "Agency"}
    assert (h["leavers_needed"] > h["leavers_now"]).all()
