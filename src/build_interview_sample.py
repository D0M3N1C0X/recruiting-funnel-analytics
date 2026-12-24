"""
The example the Interview check page opens with, in the two files a company would load:

- data/interview_cards.csv, one row per scorecard. The scores are the ones in interview_scores.csv, to the decimal: a
  structured interview is two interviewers marking five criteria from 1 to 5, and its ten marks average exactly to the
  score already published; an unstructured one is a single overall impression.
- data/hire_results.csv, one row per hire: rating, first day and, for who left, last day, from the employee file.

Planted here, on top of what generate_scores.py plants: the first two criteria carry more of what the hire's result
shows than the whole score does, the last two less (LEAN); two interviewers of the same candidate disagree (APART).
Nothing is planted by gender or age. Deterministic, with a seed of its own.
"""
import csv
import math

import numpy as np
import pandas as pd

import config as C

CARDS, RESULTS = C.DATA / "interview_cards.csv", C.DATA / "hire_results.csv"
CRITERIA = ["problem_solving", "role_knowledge", "working_with_others", "communication", "motivation"]
LEAN = [0.18, 0.13, 0.03, -0.09, -0.25]         # marks per standard deviation of performance; they sum to zero
APART, NOISE, SEED = 0.45, 0.55, 2028


def marks(rng: np.random.Generator, score: float, quality: float) -> np.ndarray:
    """Ten whole marks, two interviewers by five criteria, whose average is the score."""
    lean = score + np.array(LEAN) * quality + rng.normal(0, 0.25, 5)
    side = rng.normal(0, APART)
    wish = np.vstack([lean + side, lean - side]) + rng.normal(0, NOISE, (2, 5))
    out = np.clip(np.rint(wish), 1, 5).astype(int)
    left = round(score * 10) - int(out.sum())
    while left:
        step = 1 if left > 0 else -1
        room = (out < 5) if step > 0 else (out > 1)
        k = np.unravel_index(np.argmax(np.where(room, (wish - out) * step, -np.inf)), out.shape)
        out[k] += step
        left -= step
    return out


def build() -> tuple[pd.DataFrame, pd.DataFrame]:
    apps = pd.read_csv(C.ATS, dtype={"employee_id": str})
    emp = pd.read_csv(C.SOURCE_EMPLOYEES, dtype={"employee_id": str}).set_index("employee_id")
    df = pd.read_csv(C.SCORES).merge(apps.drop(columns="requisition"), on="application", how="left")
    ids = df.loc[df["outcome"] == "Hired", "employee_id"]
    rating = emp.loc[ids, "performance_rating"].astype(float)
    z = ((rating - rating.mean()) / rating.std()).to_dict()
    rng = np.random.default_rng(SEED)
    rows = []
    for a in df.itertuples():
        hired = a.outcome == "Hired"
        who = f"{a.department[:2].upper()}{a.country}"
        first = {"candidate": a.application, "requisition": a.requisition, "department": a.department, "level": a.level,
                 "method": a.format, "gender": "" if a.gender == "X" else a.gender, "age_band": a.age_band}
        last = {"decision": "Rejected" if a.outcome == "Rejected" else "Passed",
                "employee_id": a.employee_id if hired else ""}
        panel = rng.choice(12, 2, replace=False) + 1
        if a.format == "Unstructured":
            rows.append({**first, "interviewer": f"{who}{panel[0]:02d}", **dict.fromkeys(CRITERIA, ""),
                         "overall": int(a.score), **last})
            continue
        r = C.PLANTED_VALIDITY[a.format]
        q = z[a.employee_id] if hired else r * (a.score - 3) / 0.8 + math.sqrt(1 - r * r) * rng.standard_normal()
        for i, m in enumerate(marks(rng, a.score, q)):
            rows.append({**first, "interviewer": f"{who}{panel[i]:02d}",
                         **dict(zip(CRITERIA, map(int, m), strict=True)), "overall": "", **last})
    hires = emp.loc[sorted(ids)].reset_index()
    out = pd.DataFrame({"employee_id": hires["employee_id"], "rating": hires["performance_rating"].astype(int),
                        "start_date": hires["hire_date"], "end_date": hires["exit_date"].fillna("")})
    return pd.DataFrame(rows), out


def write() -> int:
    cards, results = build()
    for path, df in ((CARDS, cards), (RESULTS, results)):
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(df.columns), lineterminator="\n")
            w.writeheader()
            w.writerows(df.to_dict("records"))
    return len(cards)


if __name__ == "__main__":
    print(f"{write():,} scorecards")
