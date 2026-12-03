"""
The synthetic ATS: one requisition per FY2026 hire of the portfolio's organisation, and every candidate who applied.

For each of the 859 people hired between July 2025 and June 2026 (hr-people-analytics' employee file) a requisition
opens some months before their start date - the strategic workforce plan's months to fill a post in that country and
department - and draws applicants. Each applicant moves through the six stages or stops: rejected, withdrew, or, at
the end, declined an offer. The person who was really hired is always the one who accepts, so the funnel's last
stage is the organisation's actual hires; everyone else is generated, with the effects in config.py planted.

Deterministic: the same seed and inputs give byte-identical files.
"""
import csv
import hashlib
import math
from datetime import date, timedelta

import numpy as np

import config as C


def _check(path, digest: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path.name} does not match its pinned checksum; copy it again from its repository")


def load_hires() -> list[dict]:
    _check(C.SOURCE_EMPLOYEES, C.SOURCE_SHA256)
    with C.SOURCE_EMPLOYEES.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    lo, hi = C.FY_START.isoformat(), C.FY_END.isoformat()
    return sorted((r for r in rows if lo <= r["hire_date"] <= hi), key=lambda r: (r["hire_date"], r["employee_id"]))


def hire_months() -> dict[tuple[str, str], float]:
    _check(C.HIRE_MONTHS, C.HIRE_MONTHS_SHA256)
    with C.HIRE_MONTHS.open(encoding="utf-8") as f:
        return {(r["country"], r["department"]): float(r["months"]) for r in csv.DictReader(f)}


def age_band(age: int) -> str:
    return "Under 30" if age < 30 else "30-49" if age < 50 else "50+"


def age_mix(hires: list[dict]) -> np.ndarray:
    """Applicants' age bands: the FY2026 hires' own mix, with 50+ scaled up by 1 / PLANTED_AGE_CV so that, once
    the CV screen has applied the planted penalty, the candidates left look like the people who were hired."""
    counts = np.array([sum(age_band(int(h["age"])) == b for h in hires) for b in C.AGE_BANDS], dtype=float)
    counts[C.AGE_BANDS.index("50+")] /= C.PLANTED_AGE_CV
    return counts / counts.sum()


def _candidate(rng: np.random.Generator, dept: str, ages: np.ndarray) -> dict:
    u = rng.random()
    gender = "X" if u < C.GENDER_NOT_STATED else "F" if rng.random() < C.WOMEN[dept] else "M"
    band = C.AGE_BANDS[rng.choice(3, p=ages)]
    return {"gender": gender, "age_band": band, "career_break": int(rng.random() < C.CAREER_BREAK[gender]),
            "source": C.SOURCES[rng.choice(len(C.SOURCES), p=C.SOURCE_MIX)]}


def _journey(rng: np.random.Generator, cand: dict) -> tuple[str, str]:
    """(furthest stage, how it ended) for a candidate who is not the hire, up to the final pool after interview."""
    for stage in ("CV screen", "Phone screen", "Interview"):
        if rng.random() < C.WITHDRAW[stage]:
            return stage, "Withdrew"
        p = C.PASS[stage]
        if stage == "CV screen":
            p *= C.SOURCE_CV_LIFT[cand["source"]]
            if cand["age_band"] == "50+":
                p *= C.PLANTED_AGE_CV
        if rng.random() >= min(p, 0.95):
            return stage, "Rejected"
    return "Offer", "Pool"                     # passed the interview: in the final pool, offered only if needed


def _hire_source(rng: np.random.Generator, left_early: bool) -> str:
    w = np.array([C.SOURCE_MIX[i] * C.SOURCE_CV_LIFT[s] for i, s in enumerate(C.SOURCES)])
    if left_early:
        w = w * np.array([C.LEAVER_SOURCE_WEIGHT.get(s, 1.0) for s in C.SOURCES])
    return C.SOURCES[rng.choice(len(C.SOURCES), p=w / w.sum())]


def generate() -> tuple[list[dict], list[dict]]:
    rng = np.random.default_rng(C.SEED)
    months = hire_months()
    reqs, apps = [], []
    hires = load_hires()
    ages = age_mix(hires)
    for k, h in enumerate(hires, start=1):
        dept, level, country = h["department"], h["job_level"], h["country"]
        start = date.fromisoformat(h["hire_date"])
        fill_days = int(round(months[(country, dept)] * 30.4 * math.exp(rng.normal(-0.045, 0.3))))
        opened = start - timedelta(days=fill_days)
        req = f"R{k:04d}"
        left_early = bool(h["exit_date"]) and h["exit_date"] <= C.FY_END.isoformat()
        hire = {"gender": h["gender"], "age_band": age_band(int(h["age"])),
                "career_break": int(rng.random() < C.CAREER_BREAK[h["gender"]]),
                "source": _hire_source(rng, left_early)}
        n = max(4, int(rng.poisson(C.APPLICANTS[level] * C.DEPT_VOLUME[dept])))
        pool, people = [], []
        for _ in range(n - 1):
            cand = _candidate(rng, dept, ages)
            stage, outcome = _journey(rng, cand)
            people.append([cand, stage, outcome])
            if outcome == "Pool":
                pool.append(len(people) - 1)
        # offers go down the pool in random order until one is accepted; the real hire is the one who accepts
        rng.shuffle(pool)
        declines = 0
        while declines < len(pool) and rng.random() >= C.OFFER_ACCEPT:
            people[pool[declines]][1:] = ["Offer", "Declined offer"]
            declines += 1
        for i in pool[declines:]:
            people[i][1:] = ["Interview", "Not selected"]
        people.append([hire, "Hired", "Hired"])
        order = rng.permutation(len(people))
        reqs.append({"requisition": req, "country": country, "department": dept, "level": level,
                     "opened": opened.isoformat(), "filled": start.isoformat(), "days_to_fill": fill_days,
                     "applicants": len(people), "offers": declines + 1, "hire_employee_id": h["employee_id"]})
        for j, idx in enumerate(order, start=1):
            cand, stage, outcome = people[idx]
            apps.append({"application": f"{req}-{j:03d}", "requisition": req, "country": country, "department": dept,
                         "level": level, "source": cand["source"], "gender": cand["gender"],
                         "age_band": cand["age_band"], "career_break": cand["career_break"],
                         "furthest_stage": stage, "outcome": outcome,
                         "employee_id": h["employee_id"] if stage == "Hired" else ""})
    return reqs, apps


def write() -> tuple[int, int]:
    reqs, apps = generate()
    for path, rows in ((C.REQUISITIONS, reqs), (C.ATS, apps)):
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    return len(reqs), len(apps)


if __name__ == "__main__":
    print("requisitions {}, applications {}".format(*write()))
