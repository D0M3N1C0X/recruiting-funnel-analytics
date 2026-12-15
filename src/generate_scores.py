"""
Interview scores for the synthetic ATS: data/interview_scores.csv, one row per candidate the panel scored.

The question this file lets the analysis ask is the one a selection process owes its candidates and its managers:
does the interview pick the people who go on to do the job well? To ask it with a known answer, the scores are
drawn from a model whose validity is planted (config.PLANTED_VALIDITY), and around the hires' real performance
ratings in hr-people-analytics' employee file.

The model is the textbook one for a selection stage. Every interviewed candidate has a true performance T, standard
normal in the applicant pool, and the panel sees S = r T + sqrt(1 - r^2) e, with r the format's validity. The panel
moves a candidate on when S clears a cut c, set so that the share rejected at the interview is the share
applications.csv already shows. So the people who passed have high S by construction, and the hires, who all
passed, carry a range-restricted slice of it: the trap the analysis has to correct for.

Who passed is fixed by generate.py; this file only draws scores consistent with it:

- a candidate rejected at the interview gets S from the pool's distribution below c;
- one who passed and was not hired gets S above c;
- a hire's T comes from their real performance rating (its rank among the FY2026 hires, mapped onto the
  distribution of T among people who clear c), and S is drawn from S given T, above c.

Half of the requisitions, drawn at random, ran a structured interview (the same questions, a scoring guide, the
average of five rated answers, recorded to one decimal); the others an unstructured one (a conversation and an overall
impression, recorded as a whole number). Neither format scores anyone differently by gender, age or career break.

A separate seed (config.SCORE_SEED) and a separate file: applications.csv and every number drawn from it stay
byte-identical. Deterministic: the same seed gives the same file.
"""
import csv
import math
from statistics import NormalDist

import numpy as np
import pandas as pd

import config as C

N = NormalDist()
PASSED = {"Not selected", "Declined offer", "Hired"}


def scored(apps: pd.DataFrame) -> pd.DataFrame:
    """Applications the interview panel scored: everyone who reached the interview and did not withdraw."""
    at = apps["furthest_stage"].isin(["Interview", "Offer", "Hired"]) & (apps["outcome"] != "Withdrew")
    out = apps.loc[at, ["application", "requisition", "outcome", "employee_id"]].copy()
    out["passed"] = out["outcome"].isin(PASSED)
    return out.reset_index(drop=True)


def cut(passed: pd.Series) -> float:
    """The panel's bar on S: the point of the standard normal below which the rejected share falls."""
    return N.inv_cdf(1 - float(passed.mean()))


def selected_moments(r: float, c: float) -> tuple[float, float]:
    """Mean and standard deviation of T among candidates with S > c (bivariate normal, correlation r)."""
    lam = N.pdf(c) / (1 - N.cdf(c))                  # inverse Mills ratio: mean of S above c
    return r * lam, math.sqrt(1 - r * r * lam * (lam - c))


def _truncated(rng: np.random.Generator, mean: float, sd: float, lo: float = -math.inf, hi: float = math.inf) -> float:
    """One draw from N(mean, sd) restricted to (lo, hi), by inverting the normal CDF."""
    a = 0.0 if lo == -math.inf else N.cdf((lo - mean) / sd)
    b = 1.0 if hi == math.inf else N.cdf((hi - mean) / sd)
    u = a + (b - a) * rng.random()
    return mean + sd * N.inv_cdf(min(max(u, 1e-12), 1 - 1e-12))


def rating_z(employees: pd.DataFrame, hire_ids: list[str], rng: np.random.Generator) -> dict[str, float]:
    """Each hire's rating as a standard normal score: its band of the hires' rating distribution, a random point
    inside the band (ratings are whole numbers; true performance is not)."""
    rating = employees.set_index("employee_id").loc[hire_ids, "performance_rating"].astype(int)
    n = len(rating)
    below = {k: int((rating < k).sum()) for k in range(1, 7)}
    count = rating.value_counts()
    return {e: N.inv_cdf(min(max((below[r] + rng.random() * count[r]) / n, 1e-9), 1 - 1e-9))
            for e, r in sorted(rating.items())}


def record(s: float, fmt: str) -> float:
    """What the form records: 3 at the pool's average, on a 1 to 5 scale."""
    x = min(5.0, max(1.0, 3 + 0.8 * s))
    return round(x, 1) if fmt == "Structured" else float(round(x))


def draw(apps: pd.DataFrame, employees: pd.DataFrame, seed: int,
         validity: dict[str, float] | None = None) -> pd.DataFrame:
    """Formats and scores for one draw. The analysis calls this with other seeds to see how much one pilot can vary."""
    validity = validity or C.PLANTED_VALIDITY
    rng = np.random.default_rng(seed)
    sc = scored(apps)
    reqs = sorted(sc["requisition"].unique())
    fmt = dict(zip(reqs, np.where(rng.random(len(reqs)) < C.STRUCTURED_SHARE, "Structured", "Unstructured"),
                   strict=True))
    c = cut(sc["passed"])
    hires = sorted(sc.loc[sc["outcome"] == "Hired", "employee_id"])
    z = rating_z(employees, hires, rng)
    rows = []
    for a in sc.itertuples():
        f = fmt[a.requisition]
        r = validity[f]
        if a.outcome == "Hired":
            mu, sd = selected_moments(r, c)
            t = mu + sd * z[a.employee_id]
            s = _truncated(rng, r * t, math.sqrt(1 - r * r), lo=c)
        elif a.passed:
            s = _truncated(rng, 0.0, 1.0, lo=c)
        else:
            s = _truncated(rng, 0.0, 1.0, hi=c)
        rows.append({"application": a.application, "requisition": a.requisition, "format": f,
                     "score": record(s, f)})
    return pd.DataFrame(rows)


def write() -> int:
    apps = pd.read_csv(C.ATS, dtype={"employee_id": str})
    employees = pd.read_csv(C.SOURCE_EMPLOYEES, dtype={"employee_id": str})
    df = draw(apps, employees, C.SCORE_SEED)
    with C.SCORES.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(df.columns), lineterminator="\n")
        w.writeheader()
        w.writerows(df.to_dict("records"))
    return len(df)


if __name__ == "__main__":
    print(f"interview scores: {write():,}")
