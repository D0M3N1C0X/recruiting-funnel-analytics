"""
Everything in one command, deterministic:

    python src/run_all.py

synthetic ATS (generate, generate_scores) -> funnel -> fairness -> channels and cost -> interview validity
-> reports/, the workbook and the browser
tool's test vectors; the Interview check's example, trials and vectors;
then the synthetic job search and the job-search page's test vectors.
"""
import time

import pandas as pd

import build_brief
import build_interview_sample
import build_report
import build_workbook
import config as C
import fairness
import funnel
import generate
import generate_job_search
import generate_scores
import interview_reference
import interview_trials
import job_search
import public_data
import report_html
import robustness
import sources
import tool_reference
import validity


def main() -> None:
    start = time.perf_counter()
    n_reqs, n_apps = generate.write()
    n_scores = generate_scores.write()
    n_cards = build_interview_sample.write()
    apps, reqs = funnel.load()
    C.REPORTS.mkdir(exist_ok=True)
    st = funnel.stages(apps)
    lv = funnel.yields(apps, "level")
    plan = funnel.plan_needs(apps)
    ttf = funnel.time_to_fill(reqs)
    fs = fairness.screen(apps)
    gaps = fs[fs["verdict"].str.startswith("Gap")]
    opens = (fairness.where_it_opens(apps, *_raw(gaps.iloc[0])) if len(gaps)
             else pd.DataFrame(columns=["stage", "ratio", "cumulative"]))
    q = sources.quality(apps)
    cost = sources.costs(apps, reqs)
    st.round(6).to_csv(C.REPORTS / "funnel_stages.csv", index=False)
    lv.round(4).to_csv(C.REPORTS / "yield_by_level.csv")
    plan.round(4).to_csv(C.REPORTS / "plan_fy2027.csv")
    ttf.to_csv(C.REPORTS / "time_to_fill.csv")
    fs.round(6).to_csv(C.REPORTS / "fairness_screen.csv", index=False)
    opens.round(6).to_csv(C.REPORTS / "where_it_opens.csv", index=False)
    q.round(6).to_csv(C.REPORTS / "channel_quality.csv", index=False)
    cost.round(4).to_csv(C.REPORTS / "channel_cost.csv")
    rb = {"stratified": robustness.stratified(apps), "power": robustness.power_table(apps),
          "false_alarms": robustness.false_alarms(apps), "horizon": robustness.channel_horizon(q)}
    rb["stratified"].round(6).to_csv(C.REPORTS / "robustness_stratified.csv", index=False)
    rb["power"].round(6).to_csv(C.REPORTS / "robustness_power.csv", index=False)
    pd.DataFrame([rb["false_alarms"]]).to_csv(C.REPORTS / "robustness_false_alarms.csv", index=False)
    rb["horizon"].round(4).to_csv(C.REPORTS / "robustness_channel_horizon.csv", index=False)
    vd = validity.run(plan["fy2027_hires"].sum())
    pub = public_data.run(apps)
    build_report.write(st, lv, plan, ttf, reqs, fs, opens, q, cost, rb, vd, pub)
    report_html.build()
    build_brief.build()
    n_cases = tool_reference.write(apps)
    interview_trials.write()
    n_interview = interview_reference.write()
    wb = build_workbook.build(apps, reqs)
    n_search = generate_job_search.write()
    n_search_cases = job_search.write()
    print(f"{n_reqs} requisitions, {n_apps} applications, {n_scores} interview scores -> reports/; "
          f"workbook ({len(wb.checks)} checks); "
          f"{n_cases} funnel cases; {n_cards} scorecards, "
          f"{n_interview} interview cases; job search: {n_search} applications, {n_search_cases} cases "
          f"({time.perf_counter() - start:.1f}s)")


def _raw(row: pd.Series) -> tuple:
    """(dimension, group, reference) as they are coded in the data, from a screen row's labels."""
    back = {v: k for k, v in fairness.LABELS.items()}
    return row["dimension"], back[row["group"]], back[row["reference"]]


if __name__ == "__main__":
    main()
