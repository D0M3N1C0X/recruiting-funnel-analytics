<a href="https://d0m3n1c0x.github.io/recruiting-funnel-analytics/"><picture><source media="(prefers-color-scheme: dark)" srcset="site-assets/cover-dark.png"><img alt="Where candidates are lost, and is selection fair? The 50+ impact ratio at the CV screen is 0.52, the one gap; 0 of 10 other comparisons flagged; €13,917 per agency hire who stayed, against €4,061 from the careers site." src="site-assets/cover-light.png" width="100%"></picture></a>

# recruiting-funnel-analytics

**One year of recruiting at a 4,000-person employer, read from its applicant tracking system: where candidates are
lost, whether selection is fair at every stage, whether the interview picks people who do the job well, and which
channels bring people who stay, at what cost.**

[Report](https://d0m3n1c0x.github.io/recruiting-funnel-analytics/) ·
[Funnel check for your own ATS export](https://d0m3n1c0x.github.io/recruiting-funnel-analytics/tool/) ·
[Job-search funnel, for candidates](https://d0m3n1c0x.github.io/recruiting-funnel-analytics/tool/job-search.html) ·
[Excel model](https://d0m3n1c0x.github.io/recruiting-funnel-analytics/recruiting_funnel.xlsx) ·
[One-page brief (PDF)](deliverables/brief.pdf)

<p align="center"><sub>Runs on <b>Velatura</b>, the fictional company this portfolio's HR projects share: 4,000 people in Milan, Kraków, Munich and Barcelona, one employee file, one org chart (<a href="https://github.com/D0M3N1C0X/hr-people-analytics/tree/main/data#org---the-organisation-the-portfolio-shares">the register</a>). <a href="https://d0m3n1c0x.github.io/cases/one-organisation.html">Read them as one story</a>.</sub></p>

| Question | Answer |
|---|---|
| Where are candidates lost? | The interview is the narrowest step: 15.9% go on. 9.8% of applicants withdraw along the way, the loss a recruiting team can act on |
| Is selection fair? | One gap, at one stage: candidates aged 50+ pass the CV screen at 0.52 times the rate of those under 30, beyond chance. Women and men, and people with and without a career break: no gap anywhere |
| Does the interview choose well? | Read among hires only, as most teams would, the structured interview correlates 0.21 with performance. Corrected for range restriction it is 0.37, against 0.16 for the usual conversation (planted: 0.42 and 0.19). Worth about €2,583 per hire in the first year if a standard deviation of performance is worth 40% of pay, €1,291 at the cautious 20%, for €591 of interviewer time |
| Which channels? | Referrals need 22.7 applicants per hire, the job board 48.8. Job-board and agency hires leave faster, but one year of hires is too few to confirm it |
| At what cost? | Per hire who stayed, the careers site costs €4,061 and an agency €13,917; recruiting cost about €4.7 million in the year |
| What does next year need? | The workforce plan's 681 FY2027 hires mean attracting about 26,510 applicants |
| And on real data? | The same tests on Eurostat's figures for the four countries: women find work at 0.87 to 1.41 times the men's rate, no gap. But 45 of 196 single quarters cross four-fifths against 9 of 181 four-quarter averages: one ratio alone is often noise. Older job-seekers stay out of work longer in three of four countries, and Spain has 11.7 unemployed per vacancy against 1.5 in Germany, so next year's applicant plan should be made country by country ([section 6](reports/report.md#6-the-same-questions-on-the-real-labour-market)) |

The organisation is the portfolio's own: the employer in Milan, Kraków, Munich and Barcelona that
[hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) describes. Its 859 hires of FY2026 are the
real people of that employee file; the other 33,960 candidates are synthetic, with five effects planted and stated
in [data/README.md](data/README.md), so every finding can be checked against the truth - including the ones the
analysis should *not* make.

<!-- portfolio-status:start · generated from d0m3n1c0x.github.io/map/portfolio.json by tools/map.py; edit there, not here -->
> **Status: synthetic demo.** Python, Excel and the browser tool give the same figures. The applicants are generated, so the gaps it finds say nothing about a real selection process. Last checked: 21 December 2026.
<!-- portfolio-status:end -->

## What it does

1. **The funnel** ([src/funnel.py](src/funnel.py)). Reached, went on, rejected and withdrew at each of six stages;
   applicants per hire by level and department; what the
   [strategic workforce plan](https://github.com/D0M3N1C0X/strategic-workforce-plan)'s FY2027 hires need in
   applicants.
2. **Fairness by stage** ([src/fairness.py](src/fairness.py)). At the CV screen, phone screen and interview, the
   selection rate of each group - women and men, three age bands, with and without a career break - against the
   highest. Two tests together: the **four-fifths rule** that ATS dashboards show, and a **two-proportion test
   adjusted for the number of comparisons** (Holm), because with twelve comparisons some would cross 5% by chance.
   Withdrawals are left out of the denominator: a candidate who withdrew decided, the employer did not. The overall
   gap is then traced to the stage that makes it, since overall chances are the product of the stage rates.
3. **Channels and cost** ([src/sources.py](src/sources.py)). Yield and CV pass rate by channel; leavers per
   person-year of the hires, joined to the employee file; cost per hire from
   [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model)'s cost per hire by country plus each
   channel's own cost; and cost per hire who stayed.

4. **Does the interview choose well?** ([src/validity.py](src/validity.py)). A structured interview piloted on half
   the requisitions, drawn at random: how well each format's score predicts first-year performance, corrected for
   **range restriction** (performance is only seen for people the interview passed, so hires-only correlations run
   low by design; Thorndike's Case II puts the spread back from the scores of everyone interviewed); the same pilot
   run 200 times to separate a biased method from an unlucky draw; what the gain is worth and where it breaks even
   (Brogden-Cronbach-Gleser utility); and **Cleary's test** of whether one score-to-performance line fits women and
   men, age bands and career breaks alike.
5. **Would it survive a sceptic?** ([src/robustness.py](src/robustness.py)). The checks a people analytics
   colleague would ask for next: every comparison repeated *within* department and level (Cochran-Mantel-Haenszel),
   so a gap cannot be explained away by where people applied; the smallest gap each comparison could have detected
   (power), so a "no gap" on 22 decisions is read as *not enough data*; the whole screen rerun on 200 shuffles of
   the data with no bias left in it, to measure how often it raises a false alarm (2.5%, against 5% promised; the
   four-fifths rule alone, 50.5%); and how many years of hiring each channel needs before it can be judged on
   retention.

## For the people who will use it

| If you are | Start with |
|---|---|
| An HR director or business partner with five minutes | [The one-page brief](deliverables/brief.pdf): three decisions, the caveat each needs, and what the data cannot say yet. Built from the report's numbers on every run; printable on A4 |
| The person who will run this every quarter | [The playbook](docs/playbook.md): the quarter week by week, who decides what, what to do with each verdict, the questions leaders ask, and seven pitfalls that make the exercise worthless |
| A people analytics colleague checking the work | [The methodology](docs/methodology.md): every choice, the alternative considered, the robustness checks, and the limits |
| Putting it into practice | [Templates in English and Italian](templates/): the ATS data request, the quarterly review record (the AI Act deployer's monitoring log), the notice to workers' representatives (AI Act Article 26(7); D.Lgs. 152/1997 art. 1-bis for Italy), and a blind re-review protocol for a flagged CV screen |

## What it gets right, and what it refuses to say

- **It finds the gap where it was planted, and only there.** The 50+ CV-screen gap is the one flag; the 50+ ratio at
  the phone screen (0.75 on 52 decisions) falls below four-fifths but is reported as *too few to tell*, which is
  what it is.
- **It does not mistake composition for treatment.** Women apply in different proportions by department and are
  three times as likely to have a career break; neither shows a gap, because neither was treated differently.
- **It says when a year is not enough.** The planted channel effects point the right way and do not clear the
  adjustment; the report calls them a watch item rather than a reason to move budget.
- **It refuses the hires-only reading of validity.** A correlation computed on hires is the number most teams
  would report, and it puts the structured interview at half its worth; the report shows it next to the corrected
  value and the truth, and says what the correction still cannot recover: a rating in five whole steps.
- **It says who cannot be checked.** Four hires aged 50+ are too few to test whether the interview predicts alike
  for them; the reason is the CV screen's gap, so the report sends the reader back to it.
- **A flag is a reason to look, not a finding of discrimination.** The analysis does not see what candidates bring.
  If a tool ranks or filters CVs, it is a high-risk AI system under the AI Act (Annex III, point 4(a)), and the
  employer must monitor it in use; this screen, run each quarter, is that monitoring.

## The same funnel, from the candidate's side

[The job-search funnel](https://d0m3n1c0x.github.io/recruiting-funnel-analytics/tool/job-search.html) asks the
employer's questions about one person's job search: where the applications stop (sent, screening, interview, offer),
how often and how fast employers answer, and which channels, countries and roles bring interviews. It reads any
tracker with a status column, and the export of [job-search-agent](https://github.com/D0M3N1C0X/job-search-agent)
(`jsa export`) as it is; the file stays in the browser.

One person's search is small, so the page is built for small numbers: each value is tested against all the others
with **Fisher's exact test**, adjusted for the number of values compared (Holm), and fewer than ten applications on
either side is reported as *too few to tell*. An application still waiting is left out of the rates rather than
counted as a failure. On the [synthetic example](data/job_search_sample.csv) (200 applications, two effects planted,
see [data/README.md](data/README.md)) it finds both, referrals higher and one-click applications lower, and nothing
in the other 17 comparisons. [src/job_search.py](src/job_search.py) is the reference;
[web/job_search.js](web/job_search.js) is checked against it on every change.

## Three engines, one answer

| | What | Checked by |
|---|---|---|
| Python | The pipeline: `python src/run_all.py` rebuilds the data, the report, the workbook and the tool's test cases, byte for byte. The interview validity study lives here only, checked by closed-form and simulation tests | CI on Python 3.12, 3.13 and 3.14: rebuilding must change nothing |
| Excel | [recruiting_funnel.xlsx](deliverables/recruiting_funnel.xlsx): the ATS export on one sheet, every result a live formula on it (`COUNTIFS`, `NORM.S.DIST`, Holm with `RANK` and `MAXIFS`) | LibreOffice recalculates it in CI and 138 results are reconciled with Python |
| Browser | [The funnel check](web/): load your own ATS export (CSV or Excel); it is read in the page and sent nowhere | Node recomputes five slices of the data and compares 1,690 values with Python |

## Run it

```
pip install -r requirements-dev.txt
python src/run_all.py      # data/, reports/, deliverables/, tests/fixtures/
pytest -q
node tests/js/check_engine.mjs
```

Python 3.12 or newer. The inputs from the rest of the portfolio are copied into `data/source/` and pinned by SHA-256:
a changed copy stops the build.

<!-- portfolio-map:start · generated from d0m3n1c0x.github.io/map/portfolio.json by tools/map.py; edit there, not here -->
## Part of one system

<a href="https://d0m3n1c0x.github.io/map/#map-recruiting-funnel-analytics"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://d0m3n1c0x.github.io/map/img/recruiting-funnel-analytics-dark.svg">
  <img alt="Map of the portfolio with recruiting-funnel-analytics highlighted: takes from hr-people-analytics, workforce-cost-model, strategic-workforce-plan, job-search-agent, excel-twin; gives to nothing, it is where the chain ends." src="https://d0m3n1c0x.github.io/map/img/recruiting-funnel-analytics-light.svg" width="100%">
</picture></a>

**On its own:** A year of recruiting read from the applicant tracking system: drop-off at every stage, adverse impact, channel yield and cost per hire, in three engines that agree.
**In the system:** It closes the employer's year: the plan's hires become the applicants to attract, at the cost model's price.

| | |
|---|---|
| **Takes from** | [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) (employee file) · [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model) (cost per hire) · [strategic-workforce-plan](https://github.com/D0M3N1C0X/strategic-workforce-plan) (hires and months to fill) · [job-search-agent](https://github.com/D0M3N1C0X/job-search-agent) (a candidate's own funnel) · [excel-twin](https://github.com/D0M3N1C0X/excel-twin) (the check that every Excel figure matches Python) |
| **Gives to** | the reader: it is where the chain ends |

[See the whole map →](https://d0m3n1c0x.github.io/map/) · every arrow checked against the code
<!-- portfolio-map:end -->

---

Synthetic data; not legal advice. MIT licence. By [Domenico Perroni](https://d0m3n1c0x.github.io/).
