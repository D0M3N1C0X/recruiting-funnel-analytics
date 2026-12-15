# Changelog

What changed in the analysis, newest first. Figures move only when the data or the method does, and every change
that moves a published number says so here.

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
