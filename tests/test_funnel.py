import config as C
import funnel
import generate


def test_every_requisition_has_exactly_one_hire_and_it_is_the_real_person(apps, reqs):
    h = apps[apps["outcome"] == "Hired"]
    assert len(h) == len(reqs) == len(generate.load_hires())
    assert h.groupby("requisition").size().eq(1).all()
    assert set(h["employee_id"]) == {r["employee_id"] for r in generate.load_hires()}


def test_stages_add_up(apps):
    st = funnel.stages(apps)
    for i in range(len(st) - 1):
        r = st.iloc[i]
        # who reached a stage either went on, was rejected there, or withdrew there
        assert r.reached == r.went_on + r.rejected + r.withdrew
    assert st.iloc[-1]["went_on"] == (apps["outcome"] == "Hired").sum()


def test_outcomes_match_stages(apps):
    assert set(apps.loc[apps["outcome"] == "Declined offer", "furthest_stage"]) == {"Offer"}
    assert set(apps.loc[apps["outcome"] == "Not selected", "furthest_stage"]) == {"Interview"}
    assert set(apps["furthest_stage"]) <= set(C.STAGES)


def test_plan_needs_uses_the_workforce_plan(apps):
    p = funnel.plan_needs(apps)
    assert abs(p["fy2027_hires"].sum() - 681.3) < 1
    assert (p["applicants_needed"] > p["fy2027_hires"]).all()


def test_generation_is_deterministic():
    a1, b1 = generate.generate()
    a2, b2 = generate.generate()
    assert a1 == a2 and b1 == b2


def test_applicant_ages_follow_the_hires():
    mix = generate.age_mix(generate.load_hires())
    assert abs(mix.sum() - 1) < 1e-12
    # 50+ raised by exactly the planted CV penalty, relative to the other bands
    hires = generate.load_hires()
    n = {b: sum(generate.age_band(int(h["age"])) == b for h in hires) for b in C.AGE_BANDS}
    assert abs(mix[2] / mix[1] - n["50+"] / n["30-49"] / C.PLANTED_AGE_CV) < 1e-12
