# recruiting-funnel-analytics

One year of recruiting at the portfolio's organisation - the 4,000-person employer in Milan, Kraków, Munich and
Barcelona that [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) describes - analysed from
its applicant tracking system: where candidates are lost, whether selection is fair at each stage, and which channels
bring people who stay, at what cost.

The 859 hires are the organisation's real FY2026 hires; the other 33,960 candidates are synthetic, with three effects
planted and stated in [data/README.md](data/README.md), so the analysis can be checked against the truth.

**Read the [report](reports/report.md).**

| Question | Answer |
|---|---|
| Where are candidates lost? | The interview is the narrowest step (15.9% go on); 9.8% of applicants withdraw along the way |
| Is selection fair? | One gap, where it was planted: candidates aged 50+ pass the CV screen at 0.52 times the rate of those under 30. Gender and career breaks: no gap |
| Which channels? | Referrals need 22.7 applicants per hire, the job board 48.8. Agency hires cost the most per hire who stayed (€13,917) |
| What does the plan need? | The workforce plan's 681 FY2027 hires mean attracting about 26,510 applicants |

## Run it

```
pip install -r requirements-dev.txt
python src/run_all.py      # rebuilds data/ and reports/, byte for byte
pytest -q
```

Python 3.12 or newer. Synthetic data; not legal advice.
