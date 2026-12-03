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

The base is workforce-cost-model's external recruitment cost per hire by country; the channel costs are illustrative (agency fee 18% of base pay, referral bonus €1,000, adverts per requisition Job board €450, LinkedIn €650). Per hire who stayed, Careers site is the cheapest channel (€4,061) and Agency the dearest (€13,917). FY2026 recruiting cost €4,684,177 in all.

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

---
Synthetic data. Not legal advice.
