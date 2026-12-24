"""
What web/interview.js must compute, from Python: tests/fixtures/interview_vectors.json. The example company, by way of
interviewing, and small invented companies at the sizes where a formula breaks first.
"""
import json
import math
from datetime import date

import numpy as np
import pandas as pd

import build_interview_sample as sample
import config as C
import interview_check as I

OUT = C.ROOT / "tests" / "fixtures" / "interview_vectors.json"
COLUMNS = ["gender", "age_band"]


def clean(x: object) -> object:
    """Twelve significant digits: the last bits differ between maths libraries; the check compares to 1e-9."""
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list | tuple):
        return [clean(v) for v in x]
    if isinstance(x, float):
        return float(f"{x:.12g}") if math.isfinite(x) else None
    return x


def company() -> tuple[list, list, list]:
    """The example files as the page reads them: people, scorecards, criteria."""
    cards = pd.read_csv(sample.CARDS, dtype={"employee_id": str}, keep_default_na=False)
    results = pd.read_csv(sample.RESULTS, dtype=str).set_index("employee_id")["rating"].astype(float).to_dict()
    people, sheets = [], []
    for cand, rows in cards.groupby("candidate", sort=False):
        rows = rows.to_dict("records")
        scores = []
        for r in rows:
            given = [float(r[c]) for c in sample.CRITERIA if r[c] != ""]
            scores.append(float(r["overall"]) if r["overall"] != "" else I.mean(given))
        sheets += [{"candidate": cand, "score": s, "method": rows[0]["method"]} for s in scores]
        first = rows[0]
        people.append({"id": cand, "score": round(I.mean(scores), 6), "method": first["method"],
                       "department": first["department"], "level": first["level"],
                       "gender": first["gender"], "age_band": first["age_band"],
                       "criteria": {c: I.mean([float(r[c]) for r in rows]) if first[c] != "" else None
                                    for c in sample.CRITERIA},
                       "passed": first["decision"] == "Passed", "hired": first["employee_id"] != "",
                       "result": results.get(first["employee_id"])})
    return people, sheets, sample.CRITERIA


def invented(n: int, hires: int, seed: int, others: bool = True) -> tuple[list, list, list]:
    """A small company, with whole marks (so there are ties) and a rating in five steps."""
    rng = np.random.default_rng(seed)
    people, sheets = [], []
    for i in range(n):
        t = rng.standard_normal()
        marks = np.clip(np.rint(3 + 0.5 * t + rng.normal(0, 0.9, (2, 3))), 1, 5)
        people.append({"id": f"C{i:03d}", "score": round(float(marks.mean()), 6), "method": "",
                       "department": "AB"[i % 2], "level": "L1", "gender": "FM"[i % 2],
                       "age_band": ["Under 30", "30-49", "50+"][i % 3],
                       "criteria": {f"q{k + 1}": float(marks[:, k].mean()) for k in range(3)}, "t": t})
        sheets += [{"candidate": f"C{i:03d}", "score": float(m.mean()), "method": ""} for m in marks]
    best = sorted(people, key=lambda p: (-p["score"], p["id"]))
    for k, p in enumerate(best):
        p["passed"], p["hired"] = k < 2 * hires, k < hires
        p["result"] = float(np.clip(np.rint(3 + p["t"]), 1, 5)) if p["hired"] else None
        del p["t"]
    return people if others else [p for p in people if p["hired"]], sheets, ["q1", "q2", "q3"]


def analyse(people: list, sheets: list, names: list) -> dict:
    out = {}
    methods = sorted({p["method"] for p in people})
    for m in methods:
        mine = [p for p in people if p["method"] == m]
        v = I.validity(mine)
        results = [p["result"] for p in mine if p["hired"] and p["result"] is not None]
        good = I.good_from(results)
        out[m] = {"validity": v, "within": {k: I.validity(mine, k) for k in ("department", "level")},
                  "criteria": I.criteria(mine, names), "good": good,
                  "thirds": I.thirds(mine, good) if good is not None else [],
                  "agreement": I.agreement([s for s in sheets if s["method"] == m]),
                  "worth": I.worth(v, 38000, 0.2, 0.4, 1.5, 55, len(mine) / max(1, v["hires"]))}
    v = [out[m]["validity"] for m in methods]
    return {"methods": out, "difference": I.difference(v[0], v[1]) if len(v) > 1 else None,
            "passing": I.passing(people, COLUMNS), "alike": I.alike(people, COLUMNS)}


def write() -> int:
    small = [("forty hires", invented(160, 40, 3)), ("twelve hires", invented(50, 12, 4)),
             ("hires only", invented(120, 60, 5, others=False)), ("too few", invented(20, 6, 6))]
    cases = [{"name": name, "people": x[0], "sheets": x[1], "criteria": x[2], "expected": clean(analyse(*x))}
             for name, x in small]
    d = date.fromisoformat
    stays = [["2025-01-01", None, "2025-12-31"], ["2025-01-01", None, "2026-01-01"],
             ["2025-01-01", "2025-06-01", "2025-07-01"], ["2025-01-01", "2026-01-01", "2026-06-01"],
             ["2025-01-01", "2025-12-31", "2026-06-01"], ["2025-01-01", "2024-12-01", "2026-06-01"],
             ["2025-01-01", "2025-09-01", "2025-08-01"], [None, None, "2026-01-01"]]
    out = {"example": clean(analyse(*company())), "cases": cases,
           "needed": [[r, u, I.needed(r, u)] for r in (0.19, 0.3, 0.42) for u in (None, 0.55, 1.0)],
           "needed_two": [[0.42, 0.19, u, I.needed_two(0.42, 0.19, u)] for u in (None, 0.55)],
           "stayed": [[*s, I.stayed(*(d(x) if x else None for x in s))] for s in stays]}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return len(cases) + 1


if __name__ == "__main__":
    print(f"{write()} interview cases")
