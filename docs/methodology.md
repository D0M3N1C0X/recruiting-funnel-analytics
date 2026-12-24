# Methodology

How every number in the report is produced, why it is produced that way, what else was considered, and where it
stops being trustworthy. Written for a people analytics colleague who wants to check the work or rebuild it on real
data. Each section names the module that implements it.

## 1. The data and why it is built this way

**The organisation is real within the portfolio; the candidates are not.** The 859 hires of FY2026 (1 July 2025 to
30 June 2026) are the people in hr-people-analytics' employee file, with their real department, level, country,
gender, age, pay and, where they left, exit date. Everyone else in the ATS - 33,960 candidates - is generated
([src/generate.py](../src/generate.py)), with five effects planted and documented in
[data/README.md](../data/README.md).

Why synthetic candidates around real hires, rather than all-synthetic? Because the hires are where every analysis
lands: the funnel ends in them, the channel analysis follows them into the employee file, the cost model prices
them. Keeping them real means every join is a real join, and a mistake in the ATS shows up as a mismatch with the
other repositories rather than disappearing into a self-consistent fiction.

Why plant effects? Because an analysis that cannot be checked against the truth can only be judged on style. With
the truth known, the report can be graded on three things: does it find what was planted, does it refuse to find
what was not, and does it say when the data cannot decide.

**A consequence worth knowing.** The real hires are young (4 of 859 are 50 or older). If applicants' ages were
drawn from any plausible labour-market mix, the hires' own ages would create an age gap at the final stage that no
recruiter made. Applicants' ages therefore follow the hires' ages, with the 50+ share raised by exactly what the
planted CV-screen penalty removes ([generate.age_mix](../src/generate.py)). This was found, not designed: the first
version of the screen flagged an interview gap that had not been planted, and the cause was the generator.

## 2. The funnel ([src/funnel.py](../src/funnel.py))

| Choice | Why | Alternative considered |
|---|---|---|
| Stages are *furthest stage reached*, one row per application | It is what every ATS can export, and it makes "reached" cumulative: whoever reached the interview also reached the screens | Event logs with timestamps per stage: richer (time in stage), but few exports have them and the analysis here does not need them |
| Rejected and withdrew counted apart | They have different owners: rejection is the employer's decision, withdrawal the candidate's, and only the second is fixed by moving faster or selling the role better | One "drop-off" rate, as most dashboards show: it hides which of the two problems you have |
| Applicants needed = FY2027 hires × this year's applicants per hire, by department | Department yield differs by a factor of 1.6; a single organisation-wide ratio would under-plan Customer Service | A model of yield by level within department: more precise in principle, but cells get small and the plan is by department |

Time to fill follows the workforce plan's months by construction, so it is reported as a plumbing check, not a
finding.

## 3. Fairness by stage ([src/fairness.py](../src/fairness.py))

### The selection rate

At each stage the employer decides (CV screen, phone screen, interview), the selection rate is

    moved on / (moved on + rejected)

**Withdrawals are excluded from the denominator.** A candidate who withdrew was not selected out; counting them as
rejections blames the employer for drop-off it did not cause, and if one group withdraws more (because of caring
responsibilities, or because the process is slow), it manufactures an adverse impact that is not one. The offer
stage is excluded for the same reason: there, only the candidate decides.

### Two tests, not one

1. **The four-fifths rule** (US Uniform Guidelines on Employee Selection Procedures, 1978): a group whose rate is
   below 80% of the highest group's at that stage is flagged. It is the test HR, auditors and ATS vendors know, so
   the report shows it.
2. **A two-proportion z-test against the highest group, adjusted for multiplicity with Holm's method.** Three
   dimensions and three stages make twelve comparisons; at 5% each, the chance of at least one false alarm is about
   46%. Holm's step-down procedure keeps the chance of *any* false alarm across all twelve at 5%, and is uniformly
   more powerful than Bonferroni.

A gap is reported only when both agree. The other combinations each have a name: *below four-fifths, within chance*
(too few decisions to tell: watch), *beyond chance, above four-fifths* (real but small).

**Why both?** Each fails on its own in a predictable way. The four-fifths rule ignores sample size: on 52 decisions a
ratio of 0.75 is noise, and section 4 shows that on data with no bias at all it flags something half the time. A
significance test alone flags trivially small gaps on large groups (on 16,000 CV decisions a ratio of 0.97 can be
"significant"). Requiring both answers the two questions a reviewer asks: is it big enough to matter, and is it
real?

### Where the gap opens

Overall chance of reaching an offer is the product of the stage rates, so the ratio of overall chances between two
groups is exactly the product of the stage ratios ([where_it_opens](../src/fairness.py)). This attributes the
overall gap to stages without a model, and it is the single most useful output for a recruiting lead: it says
*which* step to examine.

### Known limits

- **The reference is the highest-rate group at each stage.** That is the regulatory convention, but when the
  highest group is tiny (22 interview decisions for 50+), the reference is itself noisy and every comparison against
  it loses power. Section 4 makes this visible; a production version would require a minimum group size for the
  reference (for example 100 decisions) and fall back to the largest group.
- **Groups are compared one dimension at a time.** Intersections (women aged 50+) are not tested: cells get small
  fast, and multiplicity grows. Worth adding where volumes allow.
- **"Gender not stated" (3%) is left out** of the gender comparison rather than treated as a group.
- **A gap is not discrimination.** The analysis does not see qualifications or experience. It says where to look.

## 4. Robustness ([src/robustness.py](../src/robustness.py))

| Question a sceptic asks | Check | Result here |
|---|---|---|
| Is the gap just where people applied? | Cochran-Mantel-Haenszel test within department × level, Holm-adjusted | The 50+ CV-screen gap keeps its odds ratio (0.40 crude, 0.40 within cells); nothing else survives |
| How often does the screen cry wolf? | Shuffle the three characteristics across candidates 200 times and rerun the whole screen | The screen flags a gap in 2.5% of shuffles (it promises at most 5%); the four-fifths rule alone flags something in about half |
| Does "no gap" mean fair? | For each comparison, the smallest impact ratio detectable with 80% power at the first Holm threshold | Three comparisons could not have seen even a large gap: there, "no gap" means "not enough data" |
| When can a channel be judged on retention? | Leavers needed for a rate ratio of 1.5 to be detectable, as years of hiring | One to three years, depending on the channel |

The permutation keeps the joint distribution of the three characteristics (they are shuffled together) and breaks
only their link with selection, which is exactly the null hypothesis the screen tests.

## 5. Channels and cost ([src/sources.py](../src/sources.py))

**Leaving is measured per person-year, not as a share.** A hire in May has had two months to leave, a hire in July
twelve. Comparing shares would make channels that hired late in the year look better. Leavers per person-year of
service, compared with an exact conditional binomial test (given the total number of leavers, how they split
between two exposures), handles unequal exposure correctly.

**Cost per hire** = the workforce cost model's external recruitment cost per hire by country (read from its
configuration at a pinned checksum, parsed as data and never executed) + the channel's own cost: agency fee on base
pay, referral bonus, advertising spend divided among the hires that channel brought. The channel costs are
illustrative and say so; the base is the cost model's.

**Cost per hire who stayed** = cost per hire / share who stayed to year end. It answers the question budget owners
actually ask - what does a *lasting* hire cost - and puts a cheap channel that loses people next to a dear one that
does not.

**Known limits.** One year of hires; exposure capped at year end; no adjustment for role mix by channel (agencies
may fill harder roles). The rate ratio intervals are Wald intervals on the log scale, adequate at these counts.

## 6. Interview validity ([src/validity.py](../src/validity.py))

Fairness asks whether selection treats groups alike. Validity asks whether it chooses well, and an employer that
cannot answer the second has no defence of the first: a screen that is fair and uninformative is a lottery.

### The data and what is planted

The organisation piloted a **structured interview** on half its requisitions, drawn at random, and kept the usual
conversation on the others. Each scored candidate (everyone who reached the interview and did not withdraw) gets a
score from [src/generate_scores.py](../src/generate_scores.py): every candidate has a true performance T, standard
normal in the pool; the panel sees S = rT + sqrt(1 - r^2)e and moves the candidate on when S clears a bar. The bar is
set so the share rejected is the share in applications.csv, and the scores are drawn consistently with who passed.
A hire's T is their real performance rating from the employee file, ranked among the hires and mapped onto the
distribution of T among candidates who clear the bar.

| Planted | Value | Source |
|---|---|---|
| Validity of the structured interview, on true performance in the pool | 0.42 | Sackett, Zhang, Berry & Lievens (2022), *Journal of Applied Psychology* 107(11) |
| Validity of the unstructured interview | 0.19 | same |
| Group differences in score, either format | none | |

The scores have a seed of their own (`SCORE_SEED`), so the ATS and every earlier number are unchanged.

### Why hires only is the wrong reading, and the correction

Performance is only observed for hires, and hires passed the interview. Among them the score varies less than among
candidates, so its correlation with performance is smaller than in the pool the interview has to sort: the
**direct range restriction** problem. Thorndike's Case II correction puts the spread back:

    R = (r / u) / sqrt(1 + r^2 (1/u^2 - 1)),   u = SD(score among hires) / SD(score among everyone scored)

The ATS holds every candidate's score, so u is measured, not assumed; that is the practical reason to keep the scores
of the people who were not hired. Intervals come from 2,000 bootstrap resamples of requisitions within each format.

| Choice | Why | Alternative considered |
|---|---|---|
| Case II (direct restriction on the score) | Here the interview decides on the score, so the restriction is direct by construction | Case IV / indirect range restriction (Hunter, Schmidt & Le 2006): right when selection runs on something correlated with the score, as with a CV screen before it. On real data, the honest report gives both |
| No correction for the rating's unreliability | The generator plants no rating error beyond its five whole steps; correcting for a reliability of 0.52, as meta-analyses do, would overstate validity here | On real data, the interrater reliability of ratings is the largest correction and the most argued about (Sackett and others 2022 argue for restraint); report it separately |
| 200 redraws of the scores | One pilot can be lucky or unlucky; the spread over redraws separates what is wrong by design (hires only) from what is only noisy | A single analytic standard error: it says how wide, not whether the method is biased |

**What the correction cannot recover.** A performance rating in five whole steps carries less than true performance,
and an impression recorded as a whole number carries less than the panel saw. Over 200 redraws the corrected value
averages below the planted one for both formats, and further below for the unstructured interview, whose score is a
whole number. That is a finding, not a defect: recording a decimal from a scoring guide is part of what a structured
interview buys.

### Utility: what the gain is worth

The Brogden-Cronbach-Gleser model: value per hire per year = gain in validity x SDy x mean standard score of the
people the interview passes. SDy, the money value of one standard deviation of performance, is set at 40% of base
pay, the rule of thumb in Schmidt & Hunter (1998). It is the softest number in the section: estimates differ widely
with the complexity of the job, and utility figures computed this way have a record of
running high (Sturman 2000 shows adjustments for taxes, discounting and variable costs can cut them by more than
half). So the report also gives the **break-even**: the validity gain at which the extra interviewer time pays for
itself, at 40% and at half of it. The decision rests on the break-even being far below what the pilot and the
literature both show, not on the euro headline.

Costs are stated in config.py: 1.5 extra interviewer hours per candidate at EUR 55, and EUR 1,500 to write and
validate each interview guide, one per department and level.

### Does it predict alike? Cleary's test

Among hires, rating is regressed on score (standardised within format), group and their product. A non-zero group
term means a common line would over- or under-predict one group at every score (intercept bias); a non-zero product,
that the score predicts more steeply for one group (slope bias). Groups under 30 hires are not tested. Candidates
aged 50+ fall under that line: four hires, because the CV screen stops most of them earlier. The interview's
fairness for them cannot be checked until the CV screen is fixed, which is one more reason to fix it first.

**Known limits.** One performance rating per hire, a few months into the job for the latest; the rating comes from
the same managers who interviewed, which on real data can inflate validity (criterion contamination). The pilot is
randomised by requisition, so the two formats differ only by chance in department and level mix; with real data,
check the balance before comparing.

## 7. Three engines

The same answers are computed three ways, and CI fails if they disagree:

- **Python** is the reference. `python src/run_all.py` rebuilds data, reports, workbook and test vectors; CI runs it
  on three Python versions and fails if any committed output changes.
- **Excel**: every figure is a live formula on the ATS export itself. LibreOffice recalculates the workbook in CI
  and 138 results are reconciled with Python to 1e-9 relative.
- The **interview validity** analysis (section 6) is Python only: it is a once-a-year study, not a quarterly
  screen, and has no place in the spreadsheet or the browser tool yet. Its arithmetic is checked by closed-form and
  simulation tests instead.
- **JavaScript**: the browser tool's engine is recomputed in Node on five slices of the data and compared with
  Python on 1,690 values.

The three engines exist for a practical reason: an HR team will use the spreadsheet or the browser tool, not the
Python, and a number that differs between the tool they use and the report they read is a number nobody trusts.

## 8. The real labour market ([src/public_data.py](../src/public_data.py))

Section 6 of the report puts the first two questions to Eurostat's published statistics for the same four countries.

| Choice | Why | Alternative rejected |
|---|---|---|
| Job-finding rate (unemployed in one quarter, employed in the next) as the market's selection rate | It is a pass rate in the same sense as a stage: people who were candidates, and the share who got through | Employment rates by sex: they mix who looks for work with who is hired |
| Ratio only, no test of chance | Published aggregates are survey-weighted thousands with no sample size; a two-proportion test on them would be made up | Treating thousands as counts: p-values far too small |
| A year's average next to single quarters | Shows how often the four-fifths rule fires on noise: the national version of section 2's phone screen | Single quarters only |
| Rolling windows break at a missing quarter | 2021-Q1 is not published for Italy and Poland (the new survey regulation); a window across it would join two years | Joining the published quarters |
| Duration of unemployment by age as the age proxy | Eurostat has no transitions by age; the share looking for under a year is the nearest published figure | Unemployment rates by age: they measure who loses work as much as who finds it |
| Unemployment rate over vacancy rate | Available for all four countries (Italy publishes the rate, not vacancy counts) | Unemployed per vacancy from counts: not possible for Italy |

None of it feeds the synthetic ATS or changes a number in sections 1-5.

## 9. The Interview check ([src/interview_check.py](../src/interview_check.py))

The page at `/tool/` asks section 6's question about a company's own interviews. The page's arithmetic is a twin of the
Python, compared on every change.

| Choice | Why | Alternative rejected |
|---|---|---|
| Fisher's interval on the hires, then carried through Case II | The page must give a margin, not only a figure; on invented companies it holds the true link 94 to 96 times in 100 from 20 to 400 hires | A bootstrap: slower in a browser and no better at these sizes |
| Four answers: yes, no, reversed, cannot tell. "No" only when the whole interval lies below 0.10 | A small file rarely shows a link. "Not significant" read as "useless" would make companies drop interviews that work | A single significance flag |
| No correction when only hires have a score | The spread of everyone interviewed is not known, and the page says so instead of assuming one | A default ratio from the literature |
| Each criterion corrected for selection on the overall score (Case III), with an influence-function interval and Holm's adjustment | Among hires, someone weak on one criterion was strong on the others, so good criteria look useless or harmful. A plain correlation called sound criteria "reversed" in our trials | The correlation among hires |
| Links repeated within department, role, level and country | Raters and jobs differ; a link that comes only from those differences is not the interview's | One pooled figure |
| Agreement between interviewers as a one-way intraclass correlation, overall only | It says whether the score depends on who asks. Naming interviewers would turn a check of the method into a judgement of people | A table by interviewer |
| Fair to each group: four-fifths and Fisher's exact test at the interview, then Cleary's regression with at least 30 hires per group; a group under 2% of candidates is never the yardstick | The largest rate often belongs to a handful of people | The highest rate, whoever has it |
| "Still here after a year" counts only people who joined at least a year before the last day of the file | Counting recent leavers but not recent stayers would make it look as if more people leave | Every leaver |
| Value from the scores of the people actually hired, as a range from 20% to 40% of pay | Nobody measures the worth of performance in euro; the range and the break-even say more than a point | One figure at 40% |

How often it finds a link that is there, from [reports/interview_trials.csv](../reports/interview_trials.csv): with a true
link of 0.42, 19% of the time with 20 hires, 35% with 40, 62% with 80, 87% with 150 and nearly always with 400. With no link it
says yes in at most 3% of cases. This is why the page's usual answer to a small company is that it cannot tell yet.

**Limits.** The correction assumes the link is a straight line and that people were hired mainly on the interview score;
when they were hired on something the file does not show, it is approximate. A rating by the person who also held the
interview inflates the link. It speaks only of people who reached the interview. It has been tried on invented companies
and not yet on a real one's files. Loading real scorecards is a use of personal data: use codes, and follow the
retention rules that apply to candidates.

## 10. What changes on real data

| Here | On a real ATS |
|---|---|
| Six clean stage names | Map the ATS's own statuses to stages first; most have 15-30, some meaning "on hold" |
| Age band known for everyone | Age is often not collected; use voluntary equality monitoring, and report the response rate |
| One year | Pool at least four quarters before reading small groups; track the same screen quarterly |
| Planted truth | No truth: the robustness checks are what stands in for it |
| Interview scores for every candidate | Many ATSs keep only the hire's scorecard; without the others' scores u cannot be measured and the correction rests on an assumed one. Keep every scorecard |
| Ratings a year after hire for everyone | Ratings arrive on the review cycle; wait for one full cycle and use the first rating after six months in the job |
