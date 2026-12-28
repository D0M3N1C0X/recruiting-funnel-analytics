# Changelog

What changed in the analysis, newest first. Figures move only when the data or the method does, and every change
that moves a published number says so here.

## [Unreleased]

Fixed:

- **Files are read by the same code in every HR tool** ([design/](https://github.com/D0M3N1C0X/d0m3n1c0x.github.io/tree/main/design)): figures, dates, women and men, countries. CI
  checks that the copy here is the original.
- Dates as Excel's day number, with the month in words or packed (`20260301`) are read; they counted as missing.
- A CSV with a quotation mark never closed swallowed the rows after it; it is now refused, with the line.

Added, without changing any published number:

- **The Interview check**, at [/tool/](https://d0m3n1c0x.github.io/recruiting-funnel-analytics/tool/): a company loads its own interview scores and how its hires turned out, and reads whether the interviews
  pick the people who do the job well, which criteria carry the score, whether it treats groups alike, what it is worth,
  and what to change. It writes the interview guide, the sheet to collect the next scores and a note for management. The
  arithmetic is in [src/interview_check.py](src/interview_check.py), tried on 30,000 invented companies.
- **The funnel check moved** from `/tool/` to [/tool/funnel/](https://d0m3n1c0x.github.io/recruiting-funnel-analytics/tool/funnel/), otherwise unchanged. The job-search page stays where it was.
- `data/interview_cards.csv` and `data/hire_results.csv`: the interview study's scores written as scorecards, for the
  example. Their averages are the scores already published.

Fixed, without changing any published number:

- **The browser tools read files as Excel saves them**: a CSV in Excel's own encoding kept its accents broken, and a tab-separated
  "Unicode text" file, a title above the columns or a workbook whose first sheet is a cover note stopped the page.
  `tests/js/check_table.mjs` now checks each of them in CI. An empty file is
  now named as such.
- **The job-search page reads day-first dates** (04/06/2026), which is how Excel in Europe rewrites 2026-06-04 when it
  saves a CSV. Before, they were read as missing and the time to an answer vanished without a word.
- The brief and the methodology said three planted effects; since the interview study there are five, as the README says.

## [1.0.0] - 2026-12-21

The first tagged release. It gathers everything below.

- **For contributors and first-time readers**: a status line in the README that says how far the project has been
  tested, [CONTRIBUTING.md](CONTRIBUTING.md), issue forms and a pull request template.

## 2026-12-16: the same questions on the real labour market

Added, without changing any earlier number:

- **Section 6 of the report** ([src/public_data.py](src/public_data.py), snapshots in
  [data/public/eurostat](data/public/eurostat), refreshed by [src/fetch_eurostat.py](src/fetch_eurostat.py)): the
  four-fifths rule on Eurostat's job-finding rates of women and men in Italy, Poland, Germany and Spain (0.87 to
  1.41 today, no gap; 45 of 196 single quarters cross four-fifths against 9 of 181 four-quarter averages, 8 of them
  Poland's, ending in 2011-2014); the share of unemployed people looking for under a year, 50-64 against 25-49 (Spain 0.74,
  EU 0.81); and unemployed per vacancy (Spain 11.7, Germany 1.5) against the ATS's flat 39-42 applicants per hire.
- Methodology section 8; "What changes on real data" becomes section 9.

## 2026-12-15: does the interview choose well?

Added, without changing any earlier number (the interview scores have a seed of their own):

- **Interview scores** for the 6,156 candidates the panel scored ([data/interview_scores.csv](data/interview_scores.csv),
  [src/generate_scores.py](src/generate_scores.py)): a structured interview piloted on half the requisitions, drawn
  at random, with validity planted at the meta-analytic values (0.42 structured, 0.19 unstructured).
- **Section 5 of the report** ([src/validity.py](src/validity.py)): hires-only and range-restriction-corrected
  validity by format, with bootstrap intervals over requisitions; the same pilot redrawn 200 times; utility and
  break-even (Brogden-Cronbach-Gleser); Cleary's test of differential prediction; score gaps by group; the link with
  leaving. One figure, `reports/figures/validity_redraws.svg`.
- **Methodology section 6**, a yearly step in the playbook, and a structured interview guide and scorecard in
  English and Italian ([templates/](templates/)).
- **Tests** for the correction (closed forms and a 400,000-draw simulation), the scores file (seeded, consistent
  with the funnel), the redraws, the utility arithmetic and the report.

## Before

The funnel, fairness by stage, channels and cost, the robustness checks, the job-search funnel, the workbook and
the browser tool: see the commit history.
