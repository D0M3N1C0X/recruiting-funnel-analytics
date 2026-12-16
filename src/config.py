"""
Settings for the recruiting funnel: where the inputs come from, the funnel, and what is planted in the synthetic ATS.

The organisation is the portfolio's: the 4,000-person employer in Milan, Kraków, Munich and Barcelona whose employee
file hr-people-analytics publishes. Its 859 hires of FY2026 (July 2025 to June 2026) are the people this ATS hired;
the other candidates, their stages and dates are generated here (generate.py), with the effects below planted so
the analysis has something true to find and something false to resist.
"""
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
DELIVERABLES = ROOT / "deliverables"
WEB = ROOT / "web"
EUROSTAT = DATA / "public" / "eurostat"

# ---- Inputs from the rest of the portfolio, pinned by checksum -------------------------------------------------
SOURCE_EMPLOYEES = DATA / "source" / "employees.csv"
SOURCE_SHA256 = "372723241e92aa3d233c9298f8a0d2e713e72ff8f0c989e24a7bf743fc7da79c"   # hr-people-analytics, seed 42
HIRE_MONTHS = DATA / "source" / "swp_hire_months.csv"                                   # strategic-workforce-plan
HIRE_MONTHS_SHA256 = "2dc071adf150aed455a48ac22861b3e57ff428fcd21210ff6aa6cd966ac55046"   # at commit e8e531a
SWP_HIRES = DATA / "source" / "swp_hires_fy2027.csv"                                   # strategic-workforce-plan
SWP_HIRES_SHA256 = "83a866f9c04c50c61e8e7fe28a7ef719833afe3001f08aeae9305f987172edec"   # FY2027 hires, at e8e531a
WCM_CONFIG = DATA / "source" / "wcm_config.py.txt"                                     # workforce-cost-model
WCM_SHA256 = "7a70c7db813539b8cb5600ad6ea172945dde4c80407c73f995dc6fac84ff2fc9"         # at commit bdcfa57

# Eurostat snapshots read by public_data.py, written by fetch_eurostat.py on 16 December 2026. Real, published data.
PUBLIC_SHA256 = {
    "lfsi_long_q": "0c753c84cd7a6ca758250b2583a9e48821be591d81bd10112c8af50997277e85",
    "lfsa_ugad": "45c1787a39df9ad47c777ec44f5bacfe74a4719c4800ffe7708d8cfba8d9d1bc",
    "jvs_q_nace2": "2e8bceb3c8ebbe24ce966d3df9cea4a183f5df73964c66f39d023ddeb3c6ce87",
    "une_rt_q": "8006b4a88c5503c32d52a8a42bb0d1a8d9cf5f162853f1583897dbedc9e3f2ff",
}

ATS = DATA / "applications.csv"
REQUISITIONS = DATA / "requisitions.csv"
SCORES = DATA / "interview_scores.csv"

FY_START, FY_END = date(2025, 7, 1), date(2026, 6, 30)
SEED = 2026
SCORE_SEED = 2027          # interview scores: a stream of their own, so the ATS above never changes

COUNTRIES = ["IT", "PL", "DE", "ES"]
DEPARTMENTS = ["Customer Service", "Operations", "Tech", "Sales", "Finance", "HR"]
LEVELS = ["L1", "L2", "L3", "L4", "L5", "L6"]

# ---- The funnel -------------------------------------------------------------------------------------------------
STAGES = ["Applied", "CV screen", "Phone screen", "Interview", "Offer", "Hired"]
# Chance of being moved on from each stage to the next, for a candidate who has not withdrawn (Applied -> CV screen
# is everyone; the rates below are CV screen -> Phone screen, Phone screen -> Interview, Interview -> final pool).
PASS = {"CV screen": 0.34, "Phone screen": 0.55, "Interview": 0.42}
WITHDRAW = {"CV screen": 0.05, "Phone screen": 0.09, "Interview": 0.07}   # candidates who drop out at that stage
OFFER_ACCEPT = 0.80                       # an offer is accepted four times in five; a decline goes to the next in line

# Applicants per requisition: a base by level, scaled by department (volume roles draw more).
APPLICANTS = {"L1": 52, "L2": 44, "L3": 32, "L4": 22, "L5": 15, "L6": 11}
DEPT_VOLUME = {"Customer Service": 1.35, "Operations": 1.10, "Tech": 0.85, "Sales": 1.00, "Finance": 0.80, "HR": 0.95}

# ---- Who applies -------------------------------------------------------------------------------------------------
WOMEN = {"Customer Service": 0.62, "Operations": 0.42, "Tech": 0.28, "Sales": 0.45, "Finance": 0.52, "HR": 0.72}
GENDER_NOT_STATED = 0.03
AGE_BANDS = ["Under 30", "30-49", "50+"]
# Applicants' ages are not set here: they follow the ages of the people the organisation actually hired in FY2026
# (generate.age_mix), with the 50+ share raised by exactly what the planted CV screen takes away. Otherwise the
# real hires, who are young, would make a gap appear at the last stage that nobody planted.
CAREER_BREAK = {"F": 0.18, "M": 0.06, "X": 0.10}     # a gap of a year or more in the CV

# ---- Channels ----------------------------------------------------------------------------------------------------
SOURCES = ["Careers site", "Job board", "LinkedIn", "Referral", "Agency"]
SOURCE_MIX = (0.28, 0.36, 0.21, 0.08, 0.07)
SOURCE_CV_LIFT = {"Careers site": 1.0, "Job board": 0.85, "LinkedIn": 1.05, "Referral": 1.6, "Agency": 1.4}
# What a channel costs on top of the recruiting team's own cost per hire (workforce-cost-model) - illustrative:
# an agency fee as a share of the hire's base pay, a referral bonus, advertising per requisition.
AGENCY_FEE = 0.18
REFERRAL_BONUS = 1000
AD_COST = {"Job board": 450, "LinkedIn": 650}

# ---- What is planted, stated openly ------------------------------------------------------------------------------
# 1. Candidates aged 50+ are moved on from the CV screen at this share of everyone else's rate - and only there.
PLANTED_AGE_CV = 0.55
# 2. Gender and career breaks are treated alike at every stage: any gap found for them is chance or composition.
# 3. Hires who left within FY2026 were more often hired through an agency: their source is drawn with these weights.
LEAVER_SOURCE_WEIGHT = {"Agency": 2.5, "Job board": 1.3}

FOUR_FIFTHS = 0.80       # the four-fifths rule: a selection rate below 80% of the highest group's is a warning

# ---- Interview validity (generate_scores.py, validity.py) --------------------------------------------------------
# Half of the requisitions, drawn at random, ran a structured interview; the others an unstructured one.
STRUCTURED_SHARE = 0.5
# 4. Planted: how well each format's score tracks true job performance in the applicant pool (operational validity).
#    The values are the meta-analytic estimates in Sackett, Zhang, Berry & Lievens (2022), Journal of Applied
#    Psychology 107(11), 2040-2068: structured interviews 0.42, unstructured 0.19.
PLANTED_VALIDITY = {"Structured": 0.42, "Unstructured": 0.19}
# 5. Planted: neither format scores candidates differently by gender, age band or career break.
REDRAWS = 200            # other draws of the scores (seeds SCORE_SEED + 1 ...), to show how much one pilot can vary

# What a better hire is worth (Brogden-Cronbach-Gleser utility), illustrative and stated:
SDY_SHARE = 0.40         # the money value of one standard deviation of performance, as a share of base pay: the
                         # rule of thumb in Schmidt & Hunter (1998); an upper-end reading, see docs/methodology.md
INTERVIEW_HOURS_EXTRA = 1.5   # interviewer hours a structured interview adds per candidate (guide, scoring, panel)
INTERVIEWER_HOUR_EUR = 55     # loaded cost of an interviewer hour
GUIDE_COST_EUR = 1500         # writing and validating one interview guide, per department and level, once
