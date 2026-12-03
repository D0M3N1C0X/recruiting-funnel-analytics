import math

import config as C
import sources


def test_cost_per_hire_comes_from_the_cost_model():
    assert sources.wcm_cost_per_hire() == {"IT": 4000, "PL": 2500, "DE": 5000, "ES": 3000}


def test_rate_test_is_symmetric_and_sane():
    assert sources._rate_p(10, 10.0, 10, 10.0) == 1.0
    assert sources._rate_p(30, 10.0, 10, 10.0) < 0.01
    assert math.isclose(sources._rate_p(30, 10.0, 10, 10.0), sources._rate_p(10, 10.0, 30, 10.0))


def test_quality_covers_every_hire(apps):
    q = sources.quality(apps)
    assert q["hires"].sum() == (apps["outcome"] == "Hired").sum()
    assert list(q["source"]) == C.SOURCES
    assert (q["ratio_low"] < q["rate_ratio"]).all() and (q["rate_ratio"] < q["ratio_high"]).all()


def test_costs_add_up(apps, reqs):
    c = sources.costs(apps, reqs)
    assert math.isclose((c["cost_per_hire"] - c["base_cost"] - c["channel_cost"]).abs().max(), 0, abs_tol=1e-9)
    # all advertising spend is carried by the channel that was advertised on
    for s, per_req in C.AD_COST.items():
        assert math.isclose(c.loc[s, "channel_cost"] * c.loc[s, "hires"], per_req * len(reqs))
    assert c.loc["Careers site", "channel_cost"] == 0
