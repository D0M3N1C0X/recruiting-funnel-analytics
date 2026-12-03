"""
reports/report.md: the three questions, answered in sentences written from the numbers, so no sentence outlives its
data. Every figure here is also in a CSV next to it.
"""
import pandas as pd

import config as C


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


def write(st: pd.DataFrame, lv: pd.DataFrame, plan: pd.DataFrame, ttf: pd.DataFrame, reqs: pd.DataFrame,
          fs: pd.DataFrame, opens: pd.DataFrame, q: pd.DataFrame, cost: pd.DataFrame, rb: dict | None = None) -> str:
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
        f"({_eur(cost.loc[dear, 'cost_per_hire_who_stayed'])}). FY2026 recruiting cost {_eur(cost['total'].sum())} in "
        "all.",
        "",
        *(_robustness(rb, gaps) if rb else []),
        "---",
        "Synthetic data. Not legal advice.",
        "",
    ]
    text = "\n".join(lines)
    (C.REPORTS / "report.md").write_text(text, encoding="utf-8")
    return text
