# ATS data request

**To:** [ATS administrator / vendor account manager]
**From:** [name, role]
**Date:** [date]
**Subject:** Applications export for the quarterly selection review, [quarter]

We run a quarterly review of selection rates by stage, to check that each step of our hiring process treats groups
of candidates consistently. Please send an export of applications with the columns below, for requisitions opened
between **[start date]** and **[end date]**, as CSV or Excel.

## Columns

| Column | Content | Required |
|---|---|---|
| `application_id` | The ATS's own identifier, pseudonymous | Yes |
| `requisition_id` | The job the application is for | Yes |
| `applied_date` | Date of application | Yes |
| `furthest_stage` | The furthest stage the candidate reached (see the mapping below) | Yes |
| `outcome` | Final status at that stage: rejected, withdrew, not selected, declined offer, hired, or still open | Yes |
| `source` | Channel the candidate came from | Yes |
| `department`, `level` | Of the requisition | Yes |
| `gender` | As self-declared, including "not stated" | If collected |
| `age_band` | Under 30, 30-49, 50+ (not date of birth) | If collected |
| `career_break` | Whether the CV shows a gap of 12 months or more, if the ATS records it | If recorded |

## What we do **not** need

Names, email addresses, phone numbers, CVs, cover letters, interview notes or free-text comments. Please leave them
out of the export.

## Stage mapping

Please list every status your system uses, with the stage it belongs to. We will map them to: Applied, CV screen,
Phone screen, Interview, Offer, Hired. Statuses meaning "on hold" or "transferred to another requisition" are
especially useful to flag.

| ATS status | Our stage | Meaning (candidate withdrew / we rejected / other) |
|---|---|---|
| [status] | [stage] | [meaning] |

## Automated steps

If any stage uses automated scoring, ranking or filtering, please tell us which stage, which tool and version, and
whether a person reviews every automated rejection.

## Handling

The export will be stored in [location] with access limited to [roles], used only for this review, and deleted after
[retention period, aligned with the record of processing]. The legal basis and retention are as stated in our record
of processing for recruitment analytics, reference [ref].
