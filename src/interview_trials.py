"""
How far the Interview check can be trusted at the sizes real companies have: reports/interview_trials.csv.

Many invented companies, each with a known truth: the panel scores the candidates, moves the better half on, hires one
in seven, and rates the hires in five whole steps. For each size and each truth, what does interview_check.py say?
The questions that matter: how often does it say "yes" when nothing is there, how often does it miss a real link, and
does its 95% interval contain what a perfect analysis of a five-step rating would find?

The second table, reports/interview_trials_criteria.csv, asks the same of the criteria on the scorecard: five of them,
three linked with performance and two not, in companies that hire on the whole score.
"""
import math

import numpy as np
import pandas as pd

import config as C
import interview_check as I

TRUTHS, HIRES, TRIALS, PER_HIRE = (0.0, 0.19, 0.42), (20, 40, 80, 150, 400), 2000, 7
OUT, OUT_CRITERIA = C.REPORTS / "interview_trials.csv", C.REPORTS / "interview_trials_criteria.csv"
LINKS, CRITERIA_HIRES, CRITERIA_TRIALS = (0.45, 0.30, 0.15, 0.0, 0.0), (40, 80, 300), 400
CUTS = np.array([-1.6, -0.6, 0.6, 1.5])          # where a rating steps up: most people get a 3


def companies(truth: float, hires: int, trials: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Correlation among hires and share of the spread they keep, one pair per invented company."""
    n = hires * PER_HIRE
    t = rng.standard_normal((trials, n))
    s = truth * t + math.sqrt(1 - truth * truth) * rng.standard_normal((trials, n))
    score = np.round(np.clip(3 + 0.8 * s, 1, 5), 1)
    half = n // 2
    order = np.argsort(-s, axis=1)[:, :half]                       # the panel moves on the better half
    chosen = np.take_along_axis(order, np.argsort(rng.random((trials, half)), axis=1)[:, :hires], axis=1)
    x = np.take_along_axis(score, chosen, axis=1)
    y = np.searchsorted(CUTS, np.take_along_axis(t, chosen, axis=1)).astype(float)
    a, b = x - x.mean(1, keepdims=True), y - y.mean(1, keepdims=True)
    r = (a * b).sum(1) / np.sqrt((a ** 2).sum(1) * (b ** 2).sum(1))
    return r, x.std(1, ddof=1) / score.std(1, ddof=1)


def run(trials: int = TRIALS, seed: int = 11) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    big = rng.standard_normal(2_000_000)
    steps = float(np.corrcoef(big, np.searchsorted(CUTS, big))[0, 1])        # what five steps keep of performance
    rows = []
    for truth in TRUTHS:
        for hires in HIRES:
            rs, us = companies(truth, hires, trials, rng)
            said, inside, links = [], 0, []
            for r, u in zip(rs.tolist(), us.tolist(), strict=True):
                lo, hi = (I.undo(x, u) for x in I.fisher_interval(r, hires - 1))
                said.append(I.verdict(lo, hi))
                inside += lo <= truth * steps <= hi
                links.append(I.undo(r, u))
            share = {k: said.count(k) / trials for k in ("yes", "unsure", "no", "against")}
            rows.append({"truth": truth, "findable": truth * steps, "hires": hires, "among_hires": rs.mean(),
                         "corrected": np.mean(links), "interval_holds": inside / trials, **share})
    return pd.DataFrame(rows)


def run_criteria(trials: int = CRITERIA_TRIALS, seed: int = 12) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    big = rng.standard_normal(2_000_000)
    steps = float(np.corrcoef(big, np.searchsorted(CUTS, big))[0, 1])
    w, names, rows = np.array(LINKS), [f"c{i}" for i in range(len(LINKS))], []
    for hires in CRITERIA_HIRES:
        n, kept = hires * PER_HIRE, {k: [] for k in names}
        for _ in range(trials):
            t = rng.standard_normal(n)
            c = w * t[:, None] + np.sqrt(1 - w * w) * rng.standard_normal((n, len(w)))
            s = c.mean(1)
            chosen = set(rng.choice(np.argsort(-s)[:n // 2], hires, replace=False).tolist())
            y = np.searchsorted(CUTS, t)
            people = [{"score": a, "criteria": dict(zip(names, b, strict=True)), "hired": i in chosen,
                       "result": float(y[i]) if i in chosen else None}
                      for i, (a, b) in enumerate(zip(s.tolist(), c.tolist(), strict=True))]
            for r in I.criteria(people, names):
                kept[r["name"]].append(r)
        for k, true in zip(names, LINKS, strict=True):
            v = kept[k]
            rows.append({"truth": true, "findable": true * steps, "hires": hires,
                         "corrected": np.mean([r["link"] for r in v]),
                         "interval_holds": np.mean([r["lo"] <= true * steps <= r["hi"] for r in v]),
                         "called": np.mean([r["verdict"] in ("yes", "against") for r in v])})
    return pd.DataFrame(rows)


def write() -> tuple[pd.DataFrame, pd.DataFrame]:
    a, b = run(), run_criteria()
    a.round(4).to_csv(OUT, index=False)
    b.round(4).to_csv(OUT_CRITERIA, index=False)
    return a, b


if __name__ == "__main__":
    for df in write():
        print(df.round(3).to_string(index=False))
