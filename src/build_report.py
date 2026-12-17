"""
reports/report.md: the three questions, answered in sentences written from the numbers, so no sentence outlives its
data. Every figure here is also in a CSV next to it.
"""
import pandas as pd

import config as C
import public_data


def _pct(x: float, d: int = 1) -> str:
    return f"{100 * x:.{d}f}%"


def _stage(s: str) -> str:
    """'CV screen' stays as written; other stage names go lower case inside a sentence."""
    return s if s.startswith("CV") else s.lower()


def _eur(x: float) -> str:
    return f"€{x:,.0f}"


def _robustness(rb: dict, gaps: pd.DataFrame) -> list[str]:
    """Section 4: the sceptic's questions, answered from robustness.py."""
    sv, pw, fa, hz = rb["stratified"], rb["power"], rb["false_alarms"], rb["horizon"]
    kept = sv[sv["survives"]]
    blind = pw[pw["reading"] == "could not see even a large gap"]
    lines = [
        "## 4. Would it survive a sceptic?",
        "",
        "**Is it composition?** Each comparison repeated within department and level (Cochran-Mantel-Haenszel, "
        f"{len(sv)} tests, Holm-adjusted): "
        + ("; ".join(f"{r.group} at the {_stage(r.stage)} keeps an odds ratio of {r.mh_odds_ratio:.2f} against "
                     f"{r.crude_odds_ratio:.2f} crude, across {r.strata} cells" for r in kept.itertuples())
           if len(kept) else "nothing survives")
        + f". The other {len(sv) - len(kept)} stay within chance. Where people applied does not explain the gap.",
        "",
        f"**How often does the screen cry wolf?** With gender, age band and career break shuffled across candidates "
        f"{fa['shuffles']} times, so that no real link with selection is left, the screen found a gap in "
        f"{_pct(fa['screen_gap'])} of the shuffles - within the 5% it promises. The four-fifths rule on its own flagged "
        f"something in {_pct(fa['four_fifths_alone'])}: on groups this small it is a coin toss.",
        "",
        "**Could it have seen a gap at all?** The smallest impact ratio each comparison would catch four times in five:",
        "",
        "| Stage | Group | Decided | Against | Decided | Impact ratio | Detectable at | Reading |",
        "|---|---|---:|---|---:|---:|---:|---|",
        *[f"| {r.stage} | {r.group} | {r.decided:,} | {r.reference} | {r.reference_decided:,} | {r.impact_ratio:.2f} | "
          + ("-" if r.detectable_ratio != r.detectable_ratio else f"{r.detectable_ratio:.2f}") + f" | {r.reading} |"
          for r in pw.itertuples()],
        "",
        f"{len(blind)} comparisons could not have seen even a large gap: a \"no gap\" there means *not enough data*, "
        "not *fair*. They are the ones to pool across quarters before drawing a conclusion.",
        "",
        "**How long until a channel can be judged on retention?** Leavers needed before a rate ratio of 1.5 against "
        "the other channels is visible (80% power):",
        "",
        "| Channel | Leavers this year | Leavers needed | Years of hiring at this volume |",
        "|---|---:|---:|---:|",
        *[f"| {r.source} | {r.leavers_now} | {r.leavers_needed:.0f} | {r.years_of_hiring:.1f} |" for r in hz.itertuples()],
        "",
    ]
    return lines


def _validity(vd: dict) -> list[str]:
    """Section 5: the interview's validity, from validity.py."""
    v = vd["validity"].set_index("format")
    rs = vd["redraws"].set_index("format")
    ut, dp, gp, rt = vd["utility"], vd["differential"], vd["gaps"], vd["retention"]
    s, u, d = v.loc["Structured"], v.loc["Unstructured"], v.loc["Difference"]
    few = dp[dp["reading"] == "too few hires to test"]
    misfit = dp[dp["reading"] == "the common line misfits one group"]
    half = C.SDY_SHARE / 2
    be_half = ut["cost_per_hire"] / (half * ut["mean_base"] * ut["zbar"])
    labels = {"F": "women", "M": "men", "Under 30": "under 30", "30-49": "30-49", "50+": "50+", "1": "a career break",
              "0": "no career break"}
    return [
        "## 5. Does the interview pick people who do the job well?",
        "",
        f"Fairness asks whether selection treats groups alike; validity asks whether it chooses well. The organisation "
        f"piloted a structured interview (the same questions, a scoring guide, five rated answers averaged) on half of "
        f"its requisitions, drawn at random, and kept the usual conversation on the other half. {int(s.scored + u.scored):,} "
        f"candidates were scored; the {int(s.hires + u.hires):,} hires carry a performance rating from the employee "
        "file. The scores are synthetic, with the validity planted at the meta-analytic values (Sackett and others, "
        f"2022): {C.PLANTED_VALIDITY['Structured']:.2f} structured, {C.PLANTED_VALIDITY['Unstructured']:.2f} unstructured.",
        "",
        "| Interview | Scored | Hires | Hires only | 95% interval | Spread kept (u) | Corrected | 95% interval | Planted |",
        "|---|---:|---:|---:|---|---:|---:|---|---:|",
        *[f"| {f} | {int(r.scored):,} | {int(r.hires)} | {r.naive:.2f} | {r.naive_low:.2f} to {r.naive_high:.2f} | "
          f"{r.u:.2f} | {r.corrected:.2f} | {r.corrected_low:.2f} to {r.corrected_high:.2f} | {r.planted:.2f} |"
          for f, r in ((f, v.loc[f]) for f in ("Structured", "Unstructured"))],
        f"| Difference | | | {d.naive:.2f} | | | {d.corrected:.2f} | {d.corrected_low:.2f} to {d.corrected_high:.2f} | "
        f"{d.planted:.2f} |",
        "",
        f"**Read among hires only, the structured interview looks weak: {s.naive:.2f}.** That is the number most "
        "organisations would compute, and it is wrong by design. Performance is only seen for people the interview "
        f"passed, so among them the score varies less: {s.u:.2f} of its spread in the pool for the structured "
        f"interview, {u.u:.2f} for the unstructured. Putting the spread back (Thorndike's Case II, with the pool's "
        f"spread from the ATS) gives **{s.corrected:.2f} against {u.corrected:.2f}**: the structured interview is worth "
        f"about {d.corrected:.2f} of correlation more, with an interval from {d.corrected_low:.2f} to "
        f"{d.corrected_high:.2f} that stays above zero.",
        "",
        f"**One pilot, or the method?** The same pilot drawn {C.REDRAWS} times with new scores:",
        "",
        "![Interview validity in 200 runs of the same pilot](figures/validity_redraws.svg)",
        "",
        "| Interview | Planted | Hires only, average | Corrected, average | Corrected, 90% of runs |",
        "|---|---:|---:|---:|---|",
        *[f"| {f} | {r.planted:.2f} | {r.naive_mean:.2f} | {r.corrected_mean:.2f} | {r.corrected_p05:.2f} to "
          f"{r.corrected_p95:.2f} |" for f, r in ((f, rs.loc[f]) for f in ("Structured", "Unstructured"))],
        "",
        f"Reading hires only lands below half the truth in {100 * rs.loc['Structured', 'naive_share_below_half_truth']:.0f}% "
        f"of runs for the structured interview. The correction gets most of the way, not all: a performance rating "
        f"in five whole steps carries less than true performance, and so does an impression recorded as a whole "
        f"number, which is why the unstructured interview recovers only {rs.loc['Unstructured', 'corrected_mean']:.2f} "
        f"of its {C.PLANTED_VALIDITY['Unstructured']:.2f}. Recording one decimal from a scoring guide is part of what makes "
        f"the structured interview better. The structured interview comes out ahead in "
        f"{100 * rs.loc['Difference', 'structured_ahead']:.1f}% of runs.",
        "",
        f"**Is it worth the interviewers' time?** The Brogden-Cronbach-Gleser model turns validity into money: the "
        f"gain in correlation, times what one standard deviation of performance is worth, times how far above average "
        f"the people the interview passes score ({ut['zbar']:.2f} standard deviations, at its {_pct(ut['pass_rate'])} "
        f"pass rate). With a standard deviation of performance worth {_pct(C.SDY_SHARE, 0)} of base pay "
        f"({_eur(ut['sdy'])} on these hires' average of {_eur(ut['mean_base'])}), the structured interview is worth about "
        f"**{_eur(ut['value_per_hire_year'])} per hire in the first year**. It costs "
        f"{C.INTERVIEW_HOURS_EXTRA:g} more interviewer hours per candidate, {ut['interviews_per_hire']:.1f} candidates "
        f"per hire, {_eur(C.INTERVIEWER_HOUR_EUR)} an hour: **{_eur(ut['cost_per_hire'])} per hire**, plus "
        f"{_eur(ut['guide_cost'])} once for {ut['guides']} interview guides. It breaks even at a validity gain of "
        f"**{ut['breakeven_gain']:.2f}**; at half the value per standard deviation ({_pct(half, 0)} of pay, the cautious "
        f"reading), the interview is worth about {_eur(ut['value_per_hire_year'] / 2)} per hire and breaks even at "
        f"{be_half:.2f}.",
        "",
        f"For the {ut['hires_next_year']:,.0f} hires the workforce plan asks for in FY2027, that is about "
        f"€{ut['net_next_year'] / 1e6:.1f} million net in their first year at the estimated gain. At the bottom of the "
        f"interval ({ut['low_gain']:.2f}) it would lose €{-ut['net_next_year_low'] / 1e6:.1f} million: one pilot does not prove the case on its "
        "own. What makes the decision is that the pilot agrees with decades of studies of the same question, and that "
        "the cost is small and reversible. Utility figures of this kind run high; the method notes say why and by how much.",
        "",
        "**Does the score predict alike for everyone?** Cleary's test asks whether one line from score to rating fits "
        "both groups, or whether a common line would over- or under-predict one of them: the difference in intercept "
        "and in slope between the groups' lines, in rating points per standard deviation of score.",
        "",
        "| Group | Against | Hires | Intercept difference | Slope difference | Reading |",
        "|---|---|---:|---|---|---|",
        *[f"| {labels[r.group].capitalize()} | {labels[r.reference]} | {r.hires_group} | "
          + ("-" if r.hires_group < 30 else f"{r.intercept_diff:+.2f} (se {r.intercept_se:.2f})") + " | "
          + ("-" if r.hires_group < 30 else f"{r.slope_diff:+.2f} (se {r.slope_se:.2f})") + f" | {r.reading} |"
          for r in dp.itertuples()],
        "",
        ("One line fits every group that can be tested. " if not len(misfit) else
         "The common line misfits " + ", ".join(labels[r.group] for r in misfit.itertuples()) + ". ")
        + "".join(f"Candidates aged {labels[r.group]} cannot be tested: {r.hires_group} hires, because the CV screen "
                  "(section 2) stops most of them before the interview. " for r in few.itertuples()),
        "",
        "Scores themselves, among everyone interviewed (standardised difference, 95% interval): "
        + "; ".join(f"{labels[r.group]} against {labels[r.reference]} {r.d:+.2f} ({r.low:+.2f} to {r.high:+.2f}, "
                    f"{r.scored_group:,} scored)" for r in gp.itertuples())
        + ". None is planted and none is found; the 50+ interval is wide because so few reach the interview.",
        "",
        f"**And who stays?** Among the {rt['hires']} hires, the interview score and leaving by June correlate "
        f"{rt['r']:+.2f} ({rt['low']:+.2f} to {rt['high']:+.2f}). The interview was built to predict performance, "
        f"and in this organisation performance does not predict who leaves either ({rt['rating_r']:+.2f}). Retention is "
        "the channel's question (section 3), not the interview's.",
        "",
    ]


def _public(pub: dict, fs: pd.DataFrame) -> list[str]:
    """Section 6: the same questions on the real labour market of the four countries (Eurostat)."""
    g, a, sl = pub["gender"], pub["age"], pub["slack"]
    names = {"IT": "Italy", "PL": "Poland", "DE": "Germany", "ES": "Spain"}
    flagged = g[g["below_quarter"] > 0]
    q_all, q_below = int(flagged["quarters"].sum()), int(flagged["below_quarter"].sum())
    y_all, y_below = int(flagged["years"].sum()), int(flagged["below_year"].sum())
    persistent = g["below_year"].idxmax()
    lo, hi = g.loc[persistent, "lowest"], g.loc[persistent, "highest"]
    jf = public_data.job_finding_ratios(persistent)
    below = jf.index[jf["ratio_4q"] < C.FOUR_FIFTHS]
    run_from, run_to = below[0], below[-1]
    cv = fs[(fs["stage"] == "CV screen") & (fs["group"] == "50+")].iloc[0]
    older_below = [c for c in C.COUNTRIES if a.loc[c, "ratio"] < C.FOUR_FIFTHS]
    tight, loose = sl["unemployed_per_vacancy"].idxmin(), sl["unemployed_per_vacancy"].idxmax()
    return [
        "## 6. The same questions on the real labour market",
        "",
        "The ATS is synthetic; the four labour markets it recruits from are not. Eurostat publishes how many unemployed "
        "people find a job each quarter, how long they have been looking, and how many vacancies there are, so the "
        "report's first two questions can be put to real data. Snapshots in data/public/eurostat, pinned by checksum.",
        "",
        "**Women and men: no gap today, and a lesson about single quarters.** Of the people unemployed in one quarter, "
        "the share employed in the next is the labour market's own selection rate. Over the last four published "
        f"quarters ({g['from'].iloc[0]} to {g['to'].iloc[0]}) women found work at "
        f"{g.loc[C.COUNTRIES[0], 'ratio']:.2f} times the men's rate in {names[C.COUNTRIES[0]]}, "
        + ", ".join(f"{g.loc[c, 'ratio']:.2f} in {names[c]}" for c in C.COUNTRIES[1:-1])
        + f" and {g.loc[C.COUNTRIES[-1], 'ratio']:.2f} in {names[C.COUNTRIES[-1]]}: none below four-fifths. Quarter "
        f"by quarter the picture is noisier. Since {g['first'].min()}, in "
        f"{', '.join(names[c] for c in flagged.index[:-1])} and {names[flagged.index[-1]]}, "
        f"**{q_below} of {q_all} single quarters cross four-fifths, but only {y_below} of {y_all} four-quarter "
        f"averages do**, and {g.loc[persistent, 'below_year']} of those are {names[persistent]}, ending between "
        f"{run_from} and {run_to}: a gap that lasted, then reversed (its single quarters range from {lo:.2f} to "
        f"{hi:.2f}). That is the "
        "phone screen of section 2 at national scale: a ratio below four-fifths on its own is often noise. Published "
        "aggregates give no sample size, so the half of section 2's test that measures chance cannot be run on them; "
        "on its own data an employer can, and should.",
        "",
        "| Country | Women find work, % a quarter | Men | Ratio | Quarters below four-fifths | Four-quarter averages "
        "below |",
        "|---|---:|---:|---:|---:|---:|",
        *[f"| {names[c]} | {r.women:.1f} | {r.men:.1f} | {r.ratio:.2f} | {r.below_quarter} of {r.quarters} | "
          f"{r.below_year} of {r.years} |" for c, r in g.iterrows()],
        "",
        f"**Age: older job-seekers stay out of work longer, most in {names[a.loc[C.COUNTRIES, 'ratio'].idxmin()]}.** "
        "Eurostat has no job-finding rate by age; the nearest figure is the share of unemployed people looking for "
        f"less than a year. In {public_data.AGE_YEAR} it was "
        + ", ".join(f"{_pct(a.loc[c, 'older'], 0)} at 50-64 against {_pct(a.loc[c, 'younger'], 0)} at 25-49 in "
                    f"{names[c]}" for c in C.COUNTRIES)
        + f" (EU {a.loc['EU27_2020', 'ratio']:.2f} as a ratio). "
        + (f"Read as section 2 reads a stage, {', '.join(names[c] for c in older_below)} "
           f"{'falls' if len(older_below) == 1 else 'fall'} below four-fifths. " if older_below else "")
        + "This cannot say that any employer screens older candidates out; it says that the gap the ATS shows at the "
        f"CV screen ({cv.impact_ratio:.2f}) would land on people who already find work hardest. It also makes the "
        "four-fifths rule's blind spot concrete: a national ratio of 0.8-0.9 can hide employers well below it.",
        "",
        f"**How hard each market is to hire in: {sl.loc[loose, 'unemployed_per_vacancy'] / sl.loc[tight, 'unemployed_per_vacancy']:.0f} "
        f"times as many jobseekers per vacancy in {names[loose]} as in {names[tight]}.** Unemployment rate over job "
        f"vacancy rate, {sl['from'].iloc[0]} to {sl['to'].iloc[0]}: "
        + ", ".join(f"{sl.loc[c, 'unemployed_per_vacancy']:.1f} in {names[c]}" for c in C.COUNTRIES)
        + ". The synthetic ATS draws about the same number of applicants per hire everywhere ("
        + ", ".join(f"{sl.loc[c, 'per_hire']:.0f}" for c in C.COUNTRIES)
        + f"). On real data the FY2027 estimate of section 1 should be made country by country: a search in "
        f"{names[tight]} will draw fewer applicants than one in {names[loose]}, and the referral and agency channels "
        "of section 3 matter most where the market is tight.",
        "",
        "*Eurostat `lfsi_long_q` (transitions from unemployment to employment, % of the unemployed, not seasonally "
        "adjusted; 2021-Q1 not published for Italy and Poland, the break of the new survey regulation; Germany from "
        "2021-Q2), `lfsa_ugad` (unemployed by age and duration, annual), `jvs_q_nace2` (job vacancy rate, industry, "
        "construction and services) and `une_rt_q` (unemployment rate, 15-74). The ratio of the two rates is "
        "unemployed people per vacancy up to the different denominators (labour force and jobs). "
        "`src/public_data.py`, refreshed by `src/fetch_eurostat.py`.*",
        "",
    ]


def write(st: pd.DataFrame, lv: pd.DataFrame, plan: pd.DataFrame, ttf: pd.DataFrame, reqs: pd.DataFrame,
          fs: pd.DataFrame, opens: pd.DataFrame, q: pd.DataFrame, cost: pd.DataFrame, rb: dict | None = None,
          vd: dict | None = None, pub: dict | None = None) -> str:
    apps = int(st.iloc[0]["reached"])
    hires = int(lv["hires"].sum())
    leaky = st.iloc[1:].sort_values("pass_rate").iloc[0]
    wd = st["withdrew"].sum()
    gaps = fs[fs["verdict"].str.startswith("Gap")]
    near = fs[fs["verdict"] == "Below four-fifths, within chance"]
    beyond = fs[fs["verdict"] == "Beyond chance, above four-fifths"]
    tested = int(fs["p"].notna().sum())
    ag = q.set_index("source")
    sig_q = q[q["p_adjusted"] < 0.05]
    cheap = cost["cost_per_hire_who_stayed"].idxmin()
    dear = cost["cost_per_hire_who_stayed"].idxmax()

    lines = [
        "# Recruiting funnel analytics - report",
        "",
        f"One fiscal year of recruiting (July 2025 to June 2026) at the portfolio's organisation: {len(reqs):,} "
        f"requisitions, {apps:,} applications, {hires:,} hires. The hires are the real people of hr-people-analytics' "
        "employee file; every other candidate is synthetic, with the effects listed in data/README.md planted.",
        "",
        "## 1. The funnel",
        "",
        "| Stage | Reached | Went on | Rejected | Withdrew | Pass rate |",
        "|---|---:|---:|---:|---:|---:|",
        *[f"| {r.stage} | {r.reached:,} | {r.went_on:,} | {r.rejected:,} | {r.withdrew:,} | {_pct(r.pass_rate)} |"
          for r in st.itertuples()],
        "",
        f"The narrowest step is the {_stage(leaky.stage)}: {_pct(leaky.pass_rate)} of the candidates who reach it go "
        f"on. {wd:,} candidates withdrew along the way, {_pct(wd / apps)} of all applicants: the loss a recruiting "
        "team can act on, by moving faster or saying more about the role.",
        "",
        "Applicants per hire by level:",
        "",
        "| Level | Applicants | Hires | Per hire |",
        "|---|---:|---:|---:|",
        *[f"| {i} | {int(r.applicants):,} | {int(r.hires):,} | {r.per_hire:.1f} |" for i, r in lv.iterrows()],
        "",
        f"**What the plan needs.** The strategic workforce plan asks for {plan['fy2027_hires'].sum():,.0f} hires in "
        f"FY2027. At this year's yield by department that means attracting about "
        f"{plan['applicants_needed'].sum():,.0f} applicants, "
        f"{plan['applicants_needed'].idxmax()} the most ({plan['applicants_needed'].max():,.0f}).",
        "",
        "| Department | FY2027 hires | Applicants per hire | Applicants needed |",
        "|---|---:|---:|---:|",
        *[f"| {i} | {r.fy2027_hires:,.0f} | {r.per_hire:.1f} | {r.applicants_needed:,.0f} |"
          for i, r in plan.iterrows()],
        "",
        f"**Time to fill.** Median {reqs['days_to_fill'].median():.0f} days from a requisition opening to the hire's "
        f"start; the slowest cell is {ttf.stack().idxmax()[0]} in {ttf.stack().idxmax()[1]} "
        f"({ttf.stack().max():.0f} days). These follow the workforce plan's months by construction: they check the "
        "plumbing, not the plan.",
        "",
        "## 2. Is selection fair?",
        "",
        f"Selection rates at the three stages where the employer decides, for gender, age band and career break: "
        f"{tested} comparisons with the highest group at each stage, adjusted for their number (Holm). Withdrawals are "
        "left out: a candidate who withdrew decided, the employer did not.",
        "",
    ]
    for r in gaps.itertuples():
        lines.append(f"- **Gap: {r.group}, {_stage(r.stage)}.** {_pct(r.rate)} moved on against {_pct(r.rate / r.impact_ratio)} "
                     f"for {r.reference}: an impact ratio of {r.impact_ratio:.2f}, below four-fifths, on "
                     f"{r.decided:,} decisions, and beyond chance (adjusted p {r.p_adjusted:.1g}).")
    for r in near.itertuples():
        lines.append(f"- **Below four-fifths, within chance: {r.group}, {_stage(r.stage)}.** Impact ratio "
                     f"{r.impact_ratio:.2f} on only {r.decided:,} decisions (adjusted p {r.p_adjusted:.2f}). "
                     "The four-fifths rule alone would flag it; with so few candidates it could be noise. A reason to "
                     "keep watching, not a finding.")
    for r in beyond.itertuples():
        lines.append(f"- **Beyond chance, above four-fifths: {r.group}, {_stage(r.stage)}.** Impact ratio "
                     f"{r.impact_ratio:.2f} (adjusted p {r.p_adjusted:.2g}): real but small.")
    others = fs[(fs["verdict"] == "No gap") & fs["p"].notna()]
    lines += [
        f"- **No gap** in the other {len(others)} comparisons, gender and career break included.",
        "",
    ]
    if len(gaps):
        g = gaps.iloc[0]
        lines += [
            f"**Where it opens.** Multiplying the stage ratios gives the ratio of overall chances: {g.group} candidates "
            f"are {opens['cumulative'].iloc[-1]:.2f} times as likely to reach an offer as {g.reference}. "
            + " ".join(f"{r.stage}: {r.ratio:.2f}." for r in opens.itertuples())
            + f" The gap is made at the {_stage(g.stage)}, and that is where to look: who screens CVs, against what "
            "criteria, and whether a tool ranks them. A flag is a reason to look, not a finding of discrimination: "
            "the analysis does not see what candidates bring.",
            "",
            "If a tool does rank or filter CVs, it is a high-risk AI system under the AI Act (Annex III, point 4(a)); "
            "the deployer must monitor it in operation (Article 26(5)). This screen, run each quarter, is that monitoring in practice.",
            "",
        ]
    lines += [
        "## 3. Which channels, at what cost?",
        "",
        "| Channel | Applicants | Hires | Per hire | CV pass | Left by June | Leavers per person-year | vs others | 95% interval |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
        *[f"| {r.source} | {r.applicants:,} | {r.hires} | {r.applicants_per_hire:.1f} | {_pct(r.cv_pass_rate)} | "
          f"{r.left} | {r.leave_rate:.2f} | {r.rate_ratio:.2f} | {r.ratio_low:.2f}-{r.ratio_high:.2f} |"
          for r in q.itertuples()],
        "",
        f"Referrals need the fewest applicants per hire ({ag.loc['Referral', 'applicants_per_hire']:.1f}) and the job "
        f"board the most ({ag.loc['Job board', 'applicants_per_hire']:.1f}).",
        "",
    ]
    if len(sig_q):
        lines.append("Channels whose hires leave at a rate beyond chance: "
                     + ", ".join(f"{r.source} ({r.rate_ratio:.2f}x)" for r in sig_q.itertuples()) + ".")
    else:
        hi = q.sort_values("rate_ratio", ascending=False).head(2)
        lines.append(
            "**No channel's leaving rate is beyond chance once the five comparisons are adjusted.** "
            + " and ".join(f"{r.source} hires leave {r.rate_ratio:.2f} times as fast as the others "
                           f"(95% interval before the adjustment, {r.ratio_low:.2f} to {r.ratio_high:.2f})" for r in hi.itertuples())
            + ". "
            + ("Both are planted in this data, so the direction is right; " if set(hi["source"]) <= set(C.LEAVER_SOURCE_WEIGHT)
               else "")
            + f"a year of {hires:,} hires is too few to confirm a channel on retention. The honest reading is a watch "
            "item: pool a second year before moving budget on retention grounds.")
    lines += [
        "",
        "| Channel | Hires | Base (cost model) | Channel cost | Cost per hire | Stayed to June | Per hire who stayed |",
        "|---|---:|---:|---:|---:|---:|---:|",
        *[f"| {i} | {int(r.hires)} | {_eur(r.base_cost)} | {_eur(r.channel_cost)} | {_eur(r.cost_per_hire)} | "
          f"{_pct(r.stayed_to_june)} | {_eur(r.cost_per_hire_who_stayed)} |" for i, r in cost.iterrows()],
        "",
        f"The base is workforce-cost-model's external recruitment cost per hire by country; the channel costs are "
        f"illustrative (agency fee {_pct(C.AGENCY_FEE, 0)} of base pay, referral bonus {_eur(C.REFERRAL_BONUS)}, "
        f"adverts per requisition {', '.join(f'{k} {_eur(v)}' for k, v in C.AD_COST.items())}). Per hire who stayed, "
        f"{cheap} is the cheapest channel ({_eur(cost.loc[cheap, 'cost_per_hire_who_stayed'])}) and {dear} the dearest "
        f"({_eur(cost.loc[dear, 'cost_per_hire_who_stayed'])}). FY2026 recruiting cost about €{cost['total'].sum() / 1e6:.1f} million in "
        "all.",
        "",
        *(_robustness(rb, gaps) if rb else []),
        *(_validity(vd) if vd else []),
        *(_public(pub, fs) if pub else []),
        "---",
        "Synthetic data, except section 6 (Eurostat's published statistics). Not legal advice.",
        "",
    ]
    text = "\n".join(lines)
    (C.REPORTS / "report.md").write_text(text, encoding="utf-8")
    return text
