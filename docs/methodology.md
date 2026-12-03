# Methodology

How every number in the report is produced, why it is produced that way, what else was considered, and where it
stops being trustworthy. Written for a people analytics colleague who wants to check the work or rebuild it on real
data. Each section names the module that implements it.

## 1. The data and why it is built this way

**The organisation is real within the portfolio; the candidates are not.** The 859 hires of FY2026 (1 July 2025 to
30 June 2026) are the people in hr-people-analytics' employee file, with their real department, level, country,
gender, age, pay and, where they left, exit date. Everyone else in the ATS - 33,960 candidates - is generated
([src/generate.py](../src/generate.py)), with three effects planted and documented in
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

## 6. Three engines

The same answers are computed three ways, and CI fails if they disagree:

- **Python** is the reference. `python src/run_all.py` rebuilds data, reports, workbook and test vectors; CI runs it
  on three Python versions and fails if any committed output changes.
- **Excel**: every figure is a live formula on the ATS export itself. LibreOffice recalculates the workbook in CI
  and 138 results are reconciled with Python to 1e-9 relative.
- **JavaScript**: the browser tool's engine is recomputed in Node on five slices of the data and compared with
  Python on 1,690 values.

The three engines exist for a practical reason: an HR team will use the spreadsheet or the browser tool, not the
Python, and a number that differs between the tool they use and the report they read is a number nobody trusts.

## 7. What changes on real data

| Here | On a real ATS |
|---|---|
| Six clean stage names | Map the ATS's own statuses to stages first; most have 15-30, some meaning "on hold" |
| Age band known for everyone | Age is often not collected; use voluntary equality monitoring, and report the response rate |
| One year | Pool at least four quarters before reading small groups; track the same screen quarterly |
| Planted truth | No truth: the robustness checks are what stands in for it |
