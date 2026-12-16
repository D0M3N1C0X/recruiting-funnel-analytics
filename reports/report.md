# Recruiting funnel analytics - report

One fiscal year of recruiting (July 2025 to June 2026) at the portfolio's organisation: 859 requisitions, 34,819 applications, 859 hires. The hires are the real people of hr-people-analytics' employee file; every other candidate is synthetic, with the effects listed in data/README.md planted.

## 1. The funnel

| Stage | Reached | Went on | Rejected | Withdrew | Pass rate |
|---|---:|---:|---:|---:|---:|
| Applied | 34,819 | 34,819 | 0 | 0 | 100.0% |
| CV screen | 34,819 | 12,288 | 20,797 | 1,734 | 35.3% |
| Phone screen | 12,288 | 6,581 | 4,655 | 1,052 | 53.6% |
| Interview | 6,581 | 1,046 | 5,110 | 425 | 15.9% |
| Offer | 1,046 | 859 | 0 | 187 | 82.1% |

The narrowest step is the interview: 15.9% of the candidates who reach it go on. 3,398 candidates withdrew along the way, 9.8% of all applicants: the loss a recruiting team can act on, by moving faster or saying more about the role.

Applicants per hire by level:

| Level | Applicants | Hires | Per hire |
|---|---:|---:|---:|
| L1 | 12,257 | 226 | 54.2 |
| L2 | 11,764 | 243 | 48.4 |
| L3 | 6,869 | 198 | 34.7 |
| L4 | 2,653 | 115 | 23.1 |
| L5 | 1,060 | 60 | 17.7 |
| L6 | 216 | 17 | 12.7 |

**What the plan needs.** The strategic workforce plan asks for 681 hires in FY2027. At this year's yield by department that means attracting about 26,510 applicants, Customer Service the most (7,027).

| Department | FY2027 hires | Applicants per hire | Applicants needed |
|---|---:|---:|---:|
| Customer Service | 143 | 49.3 | 7,027 |
| Operations | 150 | 42.9 | 6,454 |
| Tech | 159 | 32.1 | 5,117 |
| Sales | 103 | 36.5 | 3,750 |
| Finance | 66 | 30.7 | 2,012 |
| HR | 61 | 35.5 | 2,150 |

**Time to fill.** Median 40 days from a requisition opening to the hire's start; the slowest cell is Customer Service in DE (129 days). These follow the workforce plan's months by construction: they check the plumbing, not the plan.

## 2. Is selection fair?

Selection rates at the three stages where the employer decides, for gender, age band and career break: 12 comparisons with the highest group at each stage, adjusted for their number (Holm). Withdrawals are left out: a candidate who withdrew decided, the employer did not.

- **Gap: 50+, CV screen.** 19.4% moved on against 37.4% for Under 30: an impact ratio of 0.52, below four-fifths, on 294 decisions, and beyond chance (adjusted p 3e-09).
- **Below four-fifths, within chance: 50+, phone screen.** Impact ratio 0.75 on only 52 decisions (adjusted p 0.31). The four-fifths rule alone would flag it; with so few candidates it could be noise. A reason to keep watching, not a finding.
- **No gap** in the other 10 comparisons, gender and career break included.

**Where it opens.** Multiplying the stage ratios gives the ratio of overall chances: 50+ candidates are 0.42 times as likely to reach an offer as Under 30. CV screen: 0.52. Phone screen: 0.76. Interview: 1.07. The gap is made at the CV screen, and that is where to look: who screens CVs, against what criteria, and whether a tool ranks them. A flag is a reason to look, not a finding of discrimination: the analysis does not see what candidates bring.

If a tool does rank or filter CVs, it is a high-risk AI system under the AI Act (Annex III, point 4(a)); the deployer must monitor it in operation (Article 26(5)). This screen, run each quarter, is that monitoring in practice.

## 3. Which channels, at what cost?

| Channel | Applicants | Hires | Per hire | CV pass | Left by June | Leavers per person-year | vs others | 95% interval |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Careers site | 9,804 | 216 | 45.4 | 35.5% | 29 | 0.27 | 0.69 | 0.46-1.03 |
| Job board | 12,481 | 256 | 48.8 | 31.4% | 61 | 0.47 | 1.49 | 1.08-2.06 |
| LinkedIn | 7,257 | 184 | 39.4 | 37.8% | 32 | 0.34 | 0.93 | 0.63-1.38 |
| Referral | 2,796 | 123 | 22.7 | 55.4% | 16 | 0.26 | 0.70 | 0.42-1.18 |
| Agency | 2,481 | 80 | 31.0 | 49.8% | 17 | 0.45 | 1.28 | 0.77-2.11 |

Referrals need the fewest applicants per hire (22.7) and the job board the most (48.8).

**No channel's leaving rate is beyond chance once the five comparisons are adjusted.** Job board hires leave 1.49 times as fast as the others (95% interval before the adjustment, 1.08 to 2.06) and Agency hires leave 1.28 times as fast as the others (95% interval before the adjustment, 0.77 to 2.11). Both are planted in this data, so the direction is right; a year of 859 hires is too few to confirm a channel on retention. The honest reading is a watch item: pool a second year before moving budget on retention grounds.

| Channel | Hires | Base (cost model) | Channel cost | Cost per hire | Stayed to June | Per hire who stayed |
|---|---:|---:|---:|---:|---:|---:|
| Careers site | 216 | €3,516 | €0 | €3,516 | 86.6% | €4,061 |
| Job board | 256 | €3,525 | €1,510 | €5,035 | 76.2% | €6,611 |
| LinkedIn | 184 | €3,462 | €3,035 | €6,496 | 82.6% | €7,864 |
| Referral | 123 | €3,581 | €1,000 | €4,581 | 87.0% | €5,266 |
| Agency | 80 | €3,675 | €7,285 | €10,960 | 78.8% | €13,917 |

The base is workforce-cost-model's external recruitment cost per hire by country; the channel costs are illustrative (agency fee 18% of base pay, referral bonus €1,000, adverts per requisition Job board €450, LinkedIn €650). Per hire who stayed, Careers site is the cheapest channel (€4,061) and Agency the dearest (€13,917). FY2026 recruiting cost about €4.7 million in all.

## 4. Would it survive a sceptic?

**Is it composition?** Each comparison repeated within department and level (Cochran-Mantel-Haenszel, 12 tests, Holm-adjusted): 50+ at the CV screen keeps an odds ratio of 0.40 against 0.40 crude, across 29 cells. The other 11 stay within chance. Where people applied does not explain the gap.

**How often does the screen cry wolf?** With gender, age band and career break shuffled across candidates 200 times, so that no real link with selection is left, the screen found a gap in 2.5% of the shuffles - within the 5% it promises. The four-fifths rule on its own flagged something in 50.5%: on groups this small it is a coin toss.

**Could it have seen a gap at all?** The smallest impact ratio each comparison would catch four times in five:

| Stage | Group | Decided | Against | Decided | Impact ratio | Detectable at | Reading |
|---|---|---:|---|---:|---:|---:|---|
| CV screen | Women | 16,504 | Men | 15,630 | 0.99 | 0.95 | would see a four-fifths gap |
| CV screen | 30-49 | 17,420 | Under 30 | 15,371 | 0.99 | 0.95 | would see a four-fifths gap |
| CV screen | 50+ | 294 | Under 30 | 15,371 | 0.52 | 0.72 | would see only a gap larger than four-fifths |
| CV screen | No career break | 29,044 | Career break | 4,041 | 0.98 | 0.92 | would see a four-fifths gap |
| Phone screen | Women | 5,564 | Men | 5,365 | 0.99 | 0.94 | would see a four-fifths gap |
| Phone screen | Under 30 | 5,250 | 30-49 | 5,934 | 0.98 | 0.94 | would see a four-fifths gap |
| Phone screen | 50+ | 52 | 30-49 | 5,934 | 0.75 | 0.58 | could not see even a large gap |
| Phone screen | Career break | 1,391 | No career break | 9,845 | 0.99 | 0.91 | would see a four-fifths gap |
| Interview | Men | 2,966 | Women | 3,042 | 1.00 | 0.80 | would see a four-fifths gap |
| Interview | Under 30 | 2,832 | 50+ | 22 | 0.94 | 0.12 | could not see even a large gap |
| Interview | 30-49 | 3,302 | 50+ | 22 | 0.93 | 0.12 | could not see even a large gap |
| Interview | No career break | 5,395 | Career break | 761 | 0.88 | 0.73 | would see only a gap larger than four-fifths |

3 comparisons could not have seen even a large gap: a "no gap" there means *not enough data*, not *fair*. They are the ones to pool across quarters before drawing a conclusion.

**How long until a channel can be judged on retention?** Leavers needed before a rate ratio of 1.5 against the other channels is visible (80% power):

| Channel | Leavers this year | Leavers needed | Years of hiring at this volume |
|---|---:|---:|---:|
| Careers site | 29 | 59 | 2.0 |
| Job board | 61 | 79 | 1.3 |
| LinkedIn | 32 | 60 | 1.9 |
| Referral | 16 | 53 | 3.3 |
| Agency | 17 | 54 | 3.2 |

## 5. Does the interview pick people who do the job well?

Fairness asks whether selection treats groups alike; validity asks whether it chooses well. The organisation piloted a structured interview (the same questions, a scoring guide, five rated answers averaged) on half of its requisitions, drawn at random, and kept the usual conversation on the other half. 6,156 candidates were scored; the 859 hires carry a performance rating from the employee file. The scores are synthetic, with the validity planted at the meta-analytic values (Sackett and others, 2022): 0.42 structured, 0.19 unstructured.

| Interview | Scored | Hires | Hires only | 95% interval | Spread kept (u) | Corrected | 95% interval | Planted |
|---|---:|---:|---:|---|---:|---:|---|---:|
| Structured | 3,145 | 434 | 0.21 | 0.12 to 0.30 | 0.55 | 0.37 | 0.22 to 0.50 | 0.42 |
| Unstructured | 3,011 | 425 | 0.12 | 0.02 to 0.21 | 0.73 | 0.16 | 0.03 to 0.29 | 0.19 |
| Difference | | | 0.10 | | | 0.21 | 0.02 to 0.40 | 0.23 |

**Read among hires only, the structured interview looks weak: 0.21.** That is the number most organisations would compute, and it is wrong by design. Performance is only seen for people the interview passed, so among them the score varies less: 0.55 of its spread in the pool for the structured interview, 0.73 for the unstructured. Putting the spread back (Thorndike's Case II, with the pool's spread from the ATS) gives **0.37 against 0.16**: the structured interview is worth about 0.21 of correlation more, with an interval from 0.02 to 0.40 that stays above zero.

**One pilot, or the method?** The same pilot drawn 200 times with new scores:

![Interview validity in 200 runs of the same pilot](figures/validity_redraws.svg)

| Interview | Planted | Hires only, average | Corrected, average | Corrected, 90% of runs |
|---|---:|---:|---:|---|
| Structured | 0.42 | 0.24 | 0.39 | 0.27 to 0.49 |
| Unstructured | 0.19 | 0.09 | 0.13 | 0.02 to 0.23 |

Reading hires only lands below half the truth in 24% of runs for the structured interview. The correction gets most of the way, not all: a performance rating in five whole steps carries less than true performance, and so does an impression recorded as a whole number, which is why the unstructured interview recovers only 0.13 of its 0.19. Recording one decimal from a scoring guide is part of what makes the structured interview better. The structured interview comes out ahead in 99.5% of runs.

**Is it worth the interviewers' time?** The Brogden-Cronbach-Gleser model turns validity into money: the gain in correlation, times what one standard deviation of performance is worth, times how far above average the people the interview passes score (0.80 standard deviations, at its 49.6% pass rate). With a standard deviation of performance worth 40% of base pay (€15,250 on these hires' average of €38,126), the structured interview is worth about **€2,583 per hire in the first year**. It costs 1.5 more interviewer hours per candidate, 7.2 candidates per hire, €55 an hour: **€591 per hire**, plus €52,500 once for 35 interview guides. It breaks even at a validity gain of **0.05**; at half the value per standard deviation (20% of pay, the cautious reading), the interview is worth about €1,291 per hire and breaks even at 0.10.

For the 681 hires the workforce plan asks for in FY2027, that is about €1.3 million net in their first year at the estimated gain. At the bottom of the interval (0.02) it would lose €0.3 million: one pilot does not prove the case on its own. What makes the decision is that the pilot agrees with decades of studies of the same question, and that the cost is small and reversible. Utility figures of this kind run high; the method notes say why and by how much.

**Does the score predict alike for everyone?** Cleary's test asks whether one line from score to rating fits both groups, or whether a common line would over- or under-predict one of them: the difference in intercept and in slope between the groups' lines, in rating points per standard deviation of score.

| Group | Against | Hires | Intercept difference | Slope difference | Reading |
|---|---|---:|---|---|---|
| Women | men | 431 | +0.05 (se 0.06) | -0.05 (se 0.06) | one line fits both |
| Under 30 | 30-49 | 402 | +0.11 (se 0.06) | +0.01 (se 0.06) | one line fits both |
| 50+ | 30-49 | 4 | - | - | too few hires to test |
| A career break | no career break | 121 | +0.03 (se 0.08) | -0.04 (se 0.08) | one line fits both |

One line fits every group that can be tested. Candidates aged 50+ cannot be tested: 4 hires, because the CV screen (section 2) stops most of them before the interview. 

Scores themselves, among everyone interviewed (standardised difference, 95% interval): women against men -0.01 (-0.06 to +0.04, 3,042 scored); 50+ against 30-49 +0.09 (-0.33 to +0.51, 22 scored); under 30 against 30-49 -0.02 (-0.07 to +0.03, 2,832 scored); a career break against no career break +0.05 (-0.03 to +0.12, 761 scored). None is planted and none is found; the 50+ interval is wide because so few reach the interview.

**And who stays?** Among the 859 hires, the interview score and leaving by June correlate -0.01 (-0.08 to +0.05). The interview was built to predict performance, and in this organisation performance does not predict who leaves either (-0.01). Retention is the channel's question (section 3), not the interview's.

## 6. The same questions on the real labour market

The ATS is synthetic; the four labour markets it recruits from are not. Eurostat publishes how many unemployed people find a job each quarter, how long they have been looking, and how many vacancies there are, so the report's first two questions can be put to real data. Snapshots in data/public/eurostat, pinned by checksum.

**Women and men: no gap today, and a lesson about single quarters.** Of the people unemployed in one quarter, the share employed in the next is the labour market's own selection rate. Over the last four published quarters (2025-Q4 to 2026-Q3) women found work at 0.87 times the men's rate in Italy, 1.41 in Poland, 1.07 in Germany and 0.90 in Spain: none below four-fifths. Quarter by quarter the picture is noisier. Since 2010-Q2, in Italy, Poland and Spain, **45 of 196 single quarters cross four-fifths, but only 9 of 181 four-quarter averages do**, and 8 of those are Poland, ending between 2011-Q3 and 2014-Q3: a gap that lasted, then reversed (its single quarters range from 0.48 to 1.60). That is the phone screen of section 2 at national scale: a ratio below four-fifths on its own is often noise. Published aggregates give no sample size, so the half of section 2's test that measures chance cannot be run on them; on its own data an employer can, and should.

| Country | Women find work, % a quarter | Men | Ratio | Quarters below four-fifths | Four-quarter averages below |
|---|---:|---:|---:|---:|---:|
| Italy | 8.0 | 9.2 | 0.87 | 12 of 65 | 1 of 59 |
| Poland | 18.8 | 13.3 | 1.41 | 21 of 65 | 8 of 59 |
| Germany | 26.2 | 24.6 | 1.07 | 0 of 22 | 0 of 19 |
| Spain | 25.0 | 28.0 | 0.90 | 12 of 66 | 0 of 63 |

**Age: older job-seekers stay out of work longer, most in Spain.** Eurostat has no job-finding rate by age; the nearest figure is the share of unemployed people looking for less than a year. In 2025 it was 43% at 50-64 against 43% at 25-49 in Italy, 63% at 50-64 against 72% at 25-49 in Poland, 59% at 50-64 against 73% at 25-49 in Germany, 52% at 50-64 against 71% at 25-49 in Spain (EU 0.81 as a ratio). Read as section 2 reads a stage, Spain falls below four-fifths. This cannot say that any employer screens older candidates out; it says that the gap the ATS shows at the CV screen (0.52) would land on people who already find work hardest. It also makes the four-fifths rule's blind spot concrete: a national ratio of 0.8-0.9 can hide employers well below it.

**How hard each market is to hire in: 8 times as many jobseekers per vacancy in Spain as in Germany.** Unemployment rate over job vacancy rate, 2025-Q1 to 2025-Q4: 3.4 in Italy, 4.0 in Poland, 1.5 in Germany, 11.7 in Spain. The synthetic ATS draws about the same number of applicants per hire everywhere (40, 42, 40, 39). On real data the FY2027 estimate of section 1 should be made country by country: a search in Germany will draw fewer applicants than one in Spain, and the referral and agency channels of section 3 matter most where the market is tight.

*Eurostat `lfsi_long_q` (transitions from unemployment to employment, % of the unemployed, not seasonally adjusted; 2021-Q1 not published for Italy and Poland, the break of the new survey regulation; Germany from 2021-Q2), `lfsa_ugad` (unemployed by age and duration, annual), `jvs_q_nace2` (job vacancy rate, industry, construction and services) and `une_rt_q` (unemployment rate, 15-74). The ratio of the two rates is unemployed people per vacancy up to the different denominators (labour force and jobs). `src/public_data.py`, refreshed by `src/fetch_eurostat.py`.*

---
Synthetic data, except section 6 (Eurostat's published statistics). Not legal advice.
