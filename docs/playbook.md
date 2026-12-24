# Playbook: running the screen every quarter

For the HR business partner or talent acquisition lead who owns recruiting quality. It turns the analysis into a
routine: what to ask for, what to do with each result, who decides, and the mistakes that make the exercise
worthless. The method behind every number is in [methodology.md](methodology.md); the forms are in
[templates/](../templates/).

## The quarter at a glance

| Week | Step | Owner | Output |
|---|---|---|---|
| 1 | Request the ATS export for the quarter, plus the three previous ones | TA operations | [ATS data request](../templates/en/ats-data-request.md) sent to the ATS admin or vendor |
| 2 | Map the ATS statuses to the six stages; check the export against the hires in the HR system | People analytics | A mapping table kept with the review record, and the count of hires that do not reconcile (target: zero) |
| 2 | Run the screen: [the browser tool](https://d0m3n1c0x.github.io/recruiting-funnel-analytics/tool/funnel/), the Excel model or the Python pipeline | People analytics | The verdict table, the power reading for each comparison |
| 3 | Read the results with the TA lead, using the decision table below | HRBP + TA lead | A decision for every row that is not "No gap" |
| 3 | Complete the [quarterly review record](../templates/en/quarterly-review-record.md) and file it | HRBP | Signed record, retained with the previous quarters |
| 4 | Act: recalibrate, investigate, or keep watching; brief workers' representatives where the process uses an automated tool | TA lead; HR director for anything reported to the vendor or the representatives | Actions with owners and dates in the record |

The first quarter takes longest, because of the status mapping; after that the mapping is reused and only checked.

## What to do with each verdict

| Verdict | What it means | What to do | Who decides |
|---|---|---|---|
| **Gap: below four-fifths and beyond chance** | The group passes this stage at a clearly lower rate, and the difference is not chance | Within two weeks: look at the stage's criteria and who applies them. If a tool scores or filters at this stage, ask the vendor for the criteria and the provider's own testing; run the [CV-screen calibration](../templates/en/cv-screen-calibration.md) on a sample. Record the cause found, or that none was found | TA lead proposes, HR director signs off; legal involved if the stage uses an automated tool |
| **Below four-fifths, within chance** | The ratio looks bad but rests on too few decisions | Do not act on the ratio. Check the power table: if it says "could not see even a large gap", pool quarters until it can. Carry the row forward as a watch item | People analytics |
| **Beyond chance, above four-fifths** | A real but small difference on a large group | Note it; check whether it grows over two quarters. A small gap that is stable for a year deserves the same look as a large one | HRBP |
| **No gap** | Nothing to see *at the size the data can detect* | Read the power column before writing "fair". "Would see a four-fifths gap" supports it; "could not see even a large gap" does not | People analytics |

And for the robustness checks:

- **A gap that does not survive the stratified test** is explained by where the group applied (department, level),
  not by how it was treated at the stage. The question moves upstream: why does this group apply mostly for roles
  that are harder to pass? That is an attraction question, not a selection one.
- **A channel the horizon table says needs three years of hiring** cannot be judged on retention this year. Do not
  move budget on it; decide on cost per hire and keep tracking.

## Once a year: is the interview still choosing well?

The quarterly screen asks whether selection is fair; once a year, ask whether it is informative. After the review
cycle that gives most of the year's hires a first performance rating:

| Step | Owner | Output |
|---|---|---|
| Export the interview score of **every** candidate interviewed, with its format, from the ATS; join the hires' first rating from the HR system | People analytics | One file: candidate, requisition, format, score, and for hires the rating |
| Run the validity study with [the Interview check](https://d0m3n1c0x.github.io/recruiting-funnel-analytics/tool/) or the Python ([methodology, sections 6 and 9](methodology.md)): hires-only and corrected validity, by format; Cleary's test by group | People analytics | The validity table, with intervals, and the groups too small to test |
| Read it with the TA lead. If the corrected validity of a format is near zero, or the interval of the gain over the other format sits below break-even, review its guide; if one line does not fit a group, review the anchors with someone from that group's roles | TA lead + HRBP | A decision per format, recorded with the quarterly review |

Two things to refuse. A correlation on hires only is not the interview's validity, and reporting it will kill a good
interview. And a rating from the same manager who interviewed can flatter the interview; where possible use a second
rater's rating, or note the overlap.

## Questions leaders will ask, and the answer the analysis supports

| Question | Answer |
|---|---|
| "Are we discriminating against older candidates?" | The CV screen passes candidates aged 50+ at about half the rate of those under 30, and it is not chance or where they applied. That is a reason to examine the screen, not a finding of discrimination: the analysis does not see what candidates bring. |
| "So everything else is fair?" | Of the eleven other comparisons, seven could have detected a four-fifths gap and did not, and one only a larger gap. Three had too few decisions to detect even a large one; those stay open. |
| "Should we cut agencies?" | Per hire who stayed, an agency costs €13,917 against €4,061 from the careers site. That case stands on cost alone. On retention, one year is too few to say, and the report does not claim it. |
| "Should every role get the structured interview?" | Corrected for range restriction, its score predicts performance at 0.37 against 0.16 for the usual conversation. At about €591 of interviewer time per hire against roughly €2,583 of value in the first year, it breaks even at a gain of 0.05, far below what the pilot and the research both show. Roll it out, and keep scoring everyone so the next study can check it. |
| "How many applicants do we need next year?" | About 26,510, for the workforce plan's 681 hires, at this year's yield by department. |

## Pitfalls that make the screen worthless

1. **Counting withdrawals as rejections.** It inflates the gap for any group that withdraws more, and it blames the
   employer for a decision the candidate made. Check how the ATS records "candidate withdrew" before running
   anything.
2. **Reading a single quarter for small groups.** With 22 interview decisions for candidates aged 50+, nothing can
   be concluded either way. Pool four quarters.
3. **Running the four-fifths rule alone.** On data with no bias at all it flags something in about half of the
   runs (section 4 of the report). Reported to a works council, that is a false alarm with consequences.
4. **Testing many groups without adjusting.** Twelve comparisons at 5% each give a 46% chance of at least one false
   alarm. Use the adjusted p-value the tools give.
5. **Treating "no gap" as "fair" without the power reading.** See above.
6. **Changing the stage mapping between quarters.** A comparison over time is only valid on the same definitions.
   Keep the mapping table in the record and change it only with a note.
7. **Sharing candidate-level data more widely than the analysis needs.** The screen needs stage, outcome and the
   three characteristics; it does not need names, emails or CVs. Ask for nothing more (the data request template
   lists the columns).

## When the process uses an automated tool

If a tool ranks, filters or scores candidates, the AI Act treats it as high-risk (Annex III, point 4(a)) and the
employer, as deployer, has to monitor it in use, keep its logs, and inform workers' representatives and affected
workers before putting it into service at work (Article 26). In Italy, art. 1-bis of D.Lgs. 152/1997 adds a duty to
inform about fully automated decision or monitoring systems used in hiring. The quarterly screen is the monitoring
evidence; the [review record](../templates/en/quarterly-review-record.md) is where it is kept; the
[notice to workers' representatives](../templates/en/notice-to-representatives.md) is the starting draft for the
information duty. Each template marks the points to verify with counsel; none of this is legal advice.

## Adapting it to your organisation

- **Different characteristics.** The tools take any column with two or more groups; add disability or ethnicity
  only where it is collected lawfully through voluntary monitoring, and report the response rate next to the result.
- **Different stages.** Keep the employer-decides stages; drop the ones where only the candidate decides.
- **Smaller volumes.** Below about 1,000 applications a year, run the screen annually on pooled data and rely on the
  power table to say what it can and cannot show.
