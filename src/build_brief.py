"""
The one-page brief for a leadership meeting: deliverables/brief.html, every figure read from reports/.

A director has five minutes and three decisions to take: what to do about the gap the screen found, where the
recruiting budget goes, and what next year's plan asks of the team. The page gives those, with the one caveat each
needs, and says plainly what the data cannot yet answer. It is built for A4 and must print on one page:
tools/render_brief.py renders the PDF and refuses to write it if it runs to a second page.

Run after the pipeline (run_all.py calls it): it reads only the committed CSVs, so the brief can never disagree with
the report.
"""
from __future__ import annotations

import html

import pandas as pd

import config as C

OUT = C.ROOT / "deliverables" / "brief.html"
REPORT_URL = "https://d0m3n1c0x.github.io/recruiting-funnel-analytics/"


def _r(name: str, **kw) -> pd.DataFrame:
    return pd.read_csv(C.REPORTS / name, **kw)


def _eur(x: float) -> str:
    return f"€{x:,.0f}"


def _pct(x: float, d: int = 1) -> str:
    return f"{100 * x:.{d}f}%"


def _p(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def _name(channel: str) -> str:
    """A channel as it reads mid-sentence."""
    return {"Agency": "agencies", "Referral": "referrals", "Job board": "the job board",
            "Careers site": "the careers site"}.get(channel, channel)


def _bars(st: pd.DataFrame) -> str:
    """The funnel as horizontal bars on a linear scale, with the counts printed."""
    top = st["reached"].max()
    rows = []
    for r in st.itertuples():
        if r.stage == "CV screen":
            continue                                # everyone reaches it: the bar would repeat Applied
        w = 100 * r.reached / top
        rows.append(f'<div class="bar"><span class="lbl">{html.escape(r.stage)}</span>'
                    f'<span class="track"><span class="fill" style="width:{max(w, 0.6):.2f}%"></span></span>'
                    f'<span class="n">{r.reached:,}</span></div>')
    hired = int(st.iloc[-1]["went_on"])
    rows.append(f'<div class="bar"><span class="lbl">Hired</span><span class="track"><span class="fill" '
                f'style="width:{max(100 * hired / top, 0.6):.2f}%"></span></span><span class="n">{hired:,}</span></div>')
    return "\n".join(rows)


def build() -> str:
    st = _r("funnel_stages.csv")
    fs = _r("fairness_screen.csv")
    opens = _r("where_it_opens.csv")
    q = _r("channel_quality.csv")
    cost = _r("channel_cost.csv", index_col=0)
    plan = _r("plan_fy2027.csv", index_col=0)
    strat = _r("robustness_stratified.csv")
    power = _r("robustness_power.csv")
    fa = _r("robustness_false_alarms.csv").iloc[0]
    horizon = _r("robustness_channel_horizon.csv").set_index("source")

    apps = int(st.iloc[0]["reached"])
    hires = int(st.iloc[-1]["went_on"])
    withdrew = int(st["withdrew"].sum())
    narrow = st.iloc[1:].sort_values("pass_rate").iloc[0]
    total_cost = cost["total"].sum()
    tested = int(fs["p"].notna().sum())
    gaps = fs[fs["verdict"].str.startswith("Gap")]
    thin = power[power["reading"] == "could not see even a large gap"]
    cheap = cost["cost_per_hire_who_stayed"].idxmin()
    dear = cost["cost_per_hire_who_stayed"].idxmax()
    sig_q = q[q["p_adjusted"] < 0.05]

    if len(gaps):
        g = gaps.iloc[0]
        s = strat[(strat["stage"] == g.stage) & (strat["group"] == g.group)].iloc[0]
        stage = g.stage.lower() if g.stage != "CV screen" else "CV screen"
        gap_html = (
            f"<p><b>Candidates aged {html.escape(g.group)} pass the {stage} at {g.impact_ratio:.2f} times the rate of "
            f"those {html.escape(g.reference.lower())}</b> ({_pct(g.rate)} against {_pct(g.rate / g.impact_ratio)}, "
            f"{g.decided:,} decisions). It is not chance (adjusted p {_p(g.p_adjusted)}), and not where they applied: "
            f"within department and level the odds ratio stays at {s.mh_odds_ratio:.2f}. Overall they are "
            f"{opens['cumulative'].iloc[-1]:.2f} times as likely to reach an offer, and the {stage} makes most of it.</p>"
            f"<p class='do'><b>Decide:</b> a blind re-review of last quarter's {stage} decisions for this group, with "
            "the vendor's criteria if a tool scores CVs; owner the TA lead, back in four weeks. A flag is a reason to "
            "look, not a finding of discrimination.</p>")
    else:
        gap_html = "<p><b>No gap</b> at any stage the employer decides.</p>"

    others = tested - len(gaps)
    rows_cost = "\n".join(
        f"<tr><td>{html.escape(i)}</td><td>{int(r.hires)}</td><td>{_eur(r.cost_per_hire)}</td>"
        f"<td>{_pct(r.stayed_to_june, 0)}</td><td><b>{_eur(r.cost_per_hire_who_stayed)}</b></td>"
        f"<td>{horizon.loc[i, 'years_of_hiring']:.1f}</td></tr>"
        for i, r in cost.sort_values("cost_per_hire_who_stayed").iterrows())
    rows_plan = "\n".join(
        f"<tr><td>{html.escape(i)}</td><td>{r.fy2027_hires:,.0f}</td><td>{r.per_hire:.1f}</td>"
        f"<td>{r.applicants_needed:,.0f}</td></tr>"
        for i, r in plan.sort_values("applicants_needed", ascending=False).iterrows())
    retention = ("no channel's leaving rate is beyond chance after adjustment" if not len(sig_q)
                 else "leaving faster beyond chance: " + ", ".join(sig_q["source"]))
    thin_list = "; ".join(f"{html.escape(r.group)} at the {r.stage.lower() if r.stage != 'CV screen' else 'CV screen'}"
                          f" ({r.decided:,} against {r.reference_decided:,})" for r in thin.itertuples())

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Recruiting FY2026 brief</title>
<style>
@page {{ size: A4; margin: 10mm 12mm; }}
:root {{ --ink:#1d1d1f; --soft:#424245; --muted:#6e6e73; --line:#d2d2d7; --wash:#f5f5f7; --accent:#0066cc;
  --flag:#c4000f; --flagwash:#fdeceb; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0 auto; max-width: 186mm; color: var(--ink); background: #fff;
  font: 9pt/1.34 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }}
header {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid var(--ink);
  padding-bottom: 2mm; margin-bottom: 3mm; }}
h1 {{ font-size: 16pt; margin: 0; letter-spacing: -.01em; }}
.meta {{ color: var(--muted); font-size: 8pt; text-align: right; }}
.kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 2mm; margin-bottom: 2.4mm; }}
.kpi {{ background: var(--wash); border-radius: 2mm; padding: 2mm 2.5mm; }}
.kpi b {{ display: block; font-size: 13pt; letter-spacing: -.01em; }}
.kpi span {{ color: var(--soft); font-size: 7.6pt; }}
h2 {{ font-size: 10.5pt; margin: 2.6mm 0 1mm; display: flex; gap: 2mm; align-items: baseline; }}
h2 .no {{ background: var(--ink); color: #fff; border-radius: 50%; width: 5mm; height: 5mm; font-size: 8pt;
  display: inline-flex; align-items: center; justify-content: center; flex: none; }}
p {{ margin: 0 0 1.4mm; }}
.do {{ border-left: 3px solid var(--accent); padding-left: 2.5mm; }}
.flag {{ background: var(--flagwash); border-left: 3px solid var(--flag); padding: 1.6mm 2.5mm; border-radius: 0 2mm 2mm 0; }}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.2pt; margin: .8mm 0 1.4mm; }}
th, td {{ padding: .5mm 1.2mm; border-bottom: 1px solid var(--line); text-align: right; }}
th:first-child, td:first-child {{ text-align: left; }}
th {{ color: var(--muted); font-weight: 600; font-size: 7.4pt; }}
.bar {{ display: grid; grid-template-columns: 22mm 1fr 14mm; align-items: center; gap: 2mm; font-size: 8pt; margin: .5mm 0; }}
.track {{ background: var(--wash); height: 3.2mm; border-radius: 1mm; overflow: hidden; }}
.fill {{ display: block; height: 100%; background: var(--accent); }}
.n {{ text-align: right; font-variant-numeric: tabular-nums; }}
.cant {{ background: var(--wash); border-radius: 2mm; padding: 1.6mm 3mm; margin-top: 2.4mm; }}
.cant ul {{ margin: .6mm 0 0; padding-left: 4mm; }}
footer {{ margin-top: 3mm; padding-top: 1.6mm; border-top: 1px solid var(--line); color: var(--muted); font-size: 7.2pt; }}
a {{ color: var(--accent); text-decoration: none; }}
</style>
</head>
<body>
<main>
<header>
  <h1>Recruiting FY2026: three decisions</h1>
  <div class="meta">July 2025 - June 2026 · Milan, Kraków, Munich, Barcelona<br>For the leadership team</div>
</header>

<div class="kpis">
  <div class="kpi"><b>{apps:,}</b><span>applications</span></div>
  <div class="kpi"><b>{hires:,}</b><span>hires</span></div>
  <div class="kpi"><b>{apps / hires:.1f}</b><span>applicants per hire</span></div>
  <div class="kpi"><b>{_pct(withdrew / apps)}</b><span>withdrew along the way</span></div>
  <div class="kpi"><b>€{total_cost / 1e6:.1f}m</b><span>recruiting cost</span></div>
</div>

<div class="cols">
<section>
  <h2><span class="no">1</span>Selection: one gap, at one step</h2>
  <div class="flag">{gap_html}</div>
  <p>The other {others} comparisons of gender, age band and career break across the CV screen, phone screen and
  interview show no gap beyond chance. The screen is tested against itself: on shuffled data with no bias it raised a
  false alarm in {_pct(fa.screen_gap)} of {int(fa.shuffles)} runs; the four-fifths rule alone did in {_pct(fa.four_fifths_alone, 0)}.</p>
</section>
<section>
  <h2>Where candidates are lost</h2>
  {_bars(st)}
  <p style="margin-top:1.4mm">The narrowest step is the {narrow.stage.lower()}: {_pct(narrow.pass_rate)} go on.
  {withdrew:,} candidates withdrew, the loss the team can act on by moving faster.</p>
</section>
</div>

<h2><span class="no">2</span>Budget: price the hire who stays, not the hire</h2>
<table>
<thead><tr><th>Channel</th><th>Hires</th><th>Cost per hire</th><th>Stayed to June</th><th>Per hire who stayed</th><th>Years to judge on retention</th></tr></thead>
<tbody>
{rows_cost}
</tbody>
</table>
<p class="do"><b>Decide:</b> move spend from {_name(dear)} to {_name(cheap)} where roles allow: per hire who
stayed, {_eur(cost.loc[dear, "cost_per_hire_who_stayed"])} through {_name(dear)} against
{_eur(cost.loc[cheap, "cost_per_hire_who_stayed"])} through {_name(cheap)}. The case rests on cost; on retention, {retention}, and the last
column says how long each channel needs before it can be judged.</p>

<h2><span class="no">3</span>FY2027: what the workforce plan asks of recruiting</h2>
<div class="cols">
<table>
<thead><tr><th>Department</th><th>Hires</th><th>Applicants per hire</th><th>Applicants needed</th></tr></thead>
<tbody>
{rows_plan}
</tbody>
</table>
<div>
<p><b>{plan["fy2027_hires"].sum():,.0f} hires need about {plan["applicants_needed"].sum():,.0f} applicants</b> at this
year's yield by department.</p>
<p class="do"><b>Decide:</b> sourcing targets by department for the first half, with
{plan["applicants_needed"].idxmax()} first; review the yield at half year.</p>
</div>
</div>

<div class="cant"><b>What the data cannot say yet</b>
<ul>
<li>Whether selection is fair for the smallest groups: {len(thin)} comparisons could not have seen even a large gap
({thin_list}). Pool four quarters before concluding.</li>
<li>Which channels bring people who stay: one year of hires is too few; telling a 1.5 times difference needs {horizon['years_of_hiring'].min():.1f} to {horizon['years_of_hiring'].max():.1f} years of hiring at this volume, depending on the channel.</li>
<li>Why the gap exists: the analysis does not see what candidates bring. That is what the re-review is for.</li>
</ul></div>

<footer>Synthetic candidates around the real hires of the portfolio's employee file; three effects planted and
documented. Method, robustness checks and templates: <a href="{REPORT_URL}">{REPORT_URL.removeprefix("https://")}</a>
· github.com/D0M3N1C0X/recruiting-funnel-analytics. Not legal advice.</footer>
</main>
</body>
</html>
"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    return page


if __name__ == "__main__":
    build()
