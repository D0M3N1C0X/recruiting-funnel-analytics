"""
Does the interview pick people who do the job well? Validity, its correction for range restriction, what a better
interview is worth, and whether its scores predict alike for women and men.

Every number is read from data/interview_scores.csv (generate_scores.py), the hires' performance ratings and exits
in the employee file, and the settings in config.py. The truth is planted (config.PLANTED_VALIDITY), so each
estimate is printed next to what it should find.

The one idea a reader needs: the organisation only sees performance for people it hired, and it hired people who
scored well. Among hires the score varies less than among candidates, so its correlation with performance looks
smaller than it is (range restriction). Thorndike's Case II correction puts the spread back, using the score's
standard deviation among everyone interviewed, which the ATS has.
"""
import math
from statistics import NormalDist

import numpy as np
import pandas as pd

import config as C
import generate_scores

N = NormalDist()
FORMATS = ["Structured", "Unstructured"]


def load() -> pd.DataFrame:
    """Every scored candidate, with the hires' rating and whether they left by 30 June 2026."""
    scores = pd.read_csv(C.SCORES)
    apps = pd.read_csv(C.ATS, dtype={"employee_id": str})
    emp = pd.read_csv(C.SOURCE_EMPLOYEES, dtype={"employee_id": str})
    return join(scores, apps, emp)


def join(scores: pd.DataFrame, apps: pd.DataFrame, emp: pd.DataFrame) -> pd.DataFrame:
    df = scores.merge(apps[["application", "outcome", "gender", "age_band", "career_break", "employee_id",
                            "department", "level"]], on="application", how="left")
    e = emp.set_index("employee_id")
    hired = df["outcome"] == "Hired"
    df.loc[hired, "rating"] = e.loc[df.loc[hired, "employee_id"], "performance_rating"].astype(float).to_numpy()
    left = e["exit_date"].fillna("").le(C.FY_END.isoformat()) & e["exit_date"].notna()
    df.loc[hired, "left"] = left.loc[df.loc[hired, "employee_id"]].astype(float).to_numpy()
    df.loc[hired, "base_salary"] = e.loc[df.loc[hired, "employee_id"], "base_salary_eur"].astype(float).to_numpy()
    return df


def case2(r: float, u: float) -> float:
    """Thorndike Case II: the correlation in the applicant pool, from r among hires and u = SD(hires) / SD(pool)."""
    return (r / u) / math.sqrt(1 + r * r * (1 / (u * u) - 1))


def estimate(df: pd.DataFrame, fmt: str) -> dict:
    """Validity for one format: the naive correlation among hires and the corrected one."""
    pool = df[df["format"] == fmt]
    h = pool[pool["outcome"] == "Hired"]
    r = float(np.corrcoef(h["score"], h["rating"])[0, 1])
    u = float(h["score"].std(ddof=1) / pool["score"].std(ddof=1))
    return {"format": fmt, "scored": len(pool), "hires": len(h), "naive": r, "u": u, "corrected": case2(r, u)}


def _boot(df: pd.DataFrame, n: int = 2000, seed: int = 7) -> pd.DataFrame:
    """Percentile intervals, resampling requisitions within each format: a requisition carries its scored pool and
    its one hire, so the pool's spread and the hires' correlation are resampled together."""
    rng = np.random.default_rng(seed)
    out = {}
    for f in FORMATS:
        x = df[df["format"] == f]
        g = x.groupby("requisition", sort=True)["score"]
        s1, s2, cnt = g.sum().to_numpy(), (x["score"] ** 2).groupby(x["requisition"]).sum().sort_index().to_numpy(), \
            g.size().to_numpy()
        h = x[x["outcome"] == "Hired"].sort_values("requisition")
        hs, hr = h["score"].to_numpy(), h["rating"].to_numpy()
        idx = rng.integers(0, len(cnt), (n, len(cnt)))
        n_pool = cnt[idx].sum(1)
        pool_var = (s2[idx].sum(1) - s1[idx].sum(1) ** 2 / n_pool) / (n_pool - 1)
        a, b = hs[idx], hr[idx]
        am, bm = a - a.mean(1, keepdims=True), b - b.mean(1, keepdims=True)
        r = (am * bm).sum(1) / np.sqrt((am ** 2).sum(1) * (bm ** 2).sum(1))
        u = np.sqrt((am ** 2).sum(1) / (len(cnt) - 1) / pool_var)
        out[f"{f}_naive"] = r
        out[f"{f}_corrected"] = (r / u) / np.sqrt(1 + r * r * (1 / (u * u) - 1))
    b = pd.DataFrame(out)
    b["difference"] = b["Structured_corrected"] - b["Unstructured_corrected"]
    return b


def validity(df: pd.DataFrame) -> pd.DataFrame:
    """One row per format: naive and corrected validity with 95% intervals, against the planted truth."""
    b = _boot(df)
    rows = []
    for f in FORMATS:
        e = estimate(df, f)
        e.update({"naive_low": b[f"{f}_naive"].quantile(0.025), "naive_high": b[f"{f}_naive"].quantile(0.975),
                  "corrected_low": b[f"{f}_corrected"].quantile(0.025),
                  "corrected_high": b[f"{f}_corrected"].quantile(0.975), "planted": C.PLANTED_VALIDITY[f]})
        rows.append(e)
    s, u = rows
    rows.append({"format": "Difference", "scored": None, "hires": None, "naive": s["naive"] - u["naive"], "u": None,
                 "corrected": s["corrected"] - u["corrected"], "corrected_low": b["difference"].quantile(0.025),
                 "corrected_high": b["difference"].quantile(0.975),
                 "planted": C.PLANTED_VALIDITY["Structured"] - C.PLANTED_VALIDITY["Unstructured"]})
    return pd.DataFrame(rows)


def redraws(apps: pd.DataFrame, emp: pd.DataFrame, n: int = C.REDRAWS) -> pd.DataFrame:
    """The same pilot run n more times, with new scores (seeds SCORE_SEED + 1 ... + n): how often each method lands
    where, and what the most a perfect analysis of a 1-to-5 rating could recover."""
    rows = []
    for k in range(1, n + 1):
        df = join(generate_scores.draw(apps, emp, C.SCORE_SEED + k), apps, emp)
        for f in FORMATS:
            e = estimate(df, f)
            rows.append({"draw": k, "format": f, "naive": e["naive"], "corrected": e["corrected"]})
    return pd.DataFrame(rows)


def redraw_summary(rd: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for f in FORMATS:
        x = rd[rd["format"] == f]
        rows.append({"format": f, "planted": C.PLANTED_VALIDITY[f],
                     "naive_mean": x["naive"].mean(), "corrected_mean": x["corrected"].mean(),
                     "corrected_p05": x["corrected"].quantile(0.05), "corrected_p95": x["corrected"].quantile(0.95),
                     "naive_share_below_half_truth": float((x["naive"] < C.PLANTED_VALIDITY[f] / 2).mean())})
    d = rd.pivot(index="draw", columns="format", values="corrected")
    diff = d["Structured"] - d["Unstructured"]
    planted = C.PLANTED_VALIDITY["Structured"] - C.PLANTED_VALIDITY["Unstructured"]
    rows.append({"format": "Difference", "planted": planted,
                 "corrected_mean": diff.mean(), "corrected_p05": diff.quantile(0.05),
                 "corrected_p95": diff.quantile(0.95), "structured_ahead": float((diff > 0).mean())})
    return pd.DataFrame(rows)


def utility(df: pd.DataFrame, val: pd.DataFrame, hires_next_year: float) -> dict:
    """What the structured interview is worth per hire and per year (Brogden-Cronbach-Gleser), what it costs, and
    the validity gain at which it breaks even."""
    rejected = float((~df["outcome"].isin(generate_scores.PASSED)).mean())
    c = N.inv_cdf(rejected)
    zbar = N.pdf(c) / (1 - rejected)                   # mean standardised score of the people the interview passes
    hires = df[df["outcome"] == "Hired"]
    sdy = C.SDY_SHARE * float(hires["base_salary"].mean())
    v = val.set_index("format")
    dr = float(v.loc["Difference", "corrected"])
    per_hire_value = dr * sdy * zbar
    interviews_per_hire = len(df) / len(hires)
    per_hire_cost = interviews_per_hire * C.INTERVIEW_HOURS_EXTRA * C.INTERVIEWER_HOUR_EUR
    guides = df[["department", "level"]].drop_duplicates().shape[0]
    breakeven = per_hire_cost / (sdy * zbar)
    return {"pass_rate": 1 - rejected, "zbar": zbar, "mean_base": float(hires["base_salary"].mean()), "sdy": sdy,
            "validity_gain": dr, "value_per_hire_year": per_hire_value, "interviews_per_hire": interviews_per_hire,
            "cost_per_hire": per_hire_cost, "guides": guides, "guide_cost": guides * C.GUIDE_COST_EUR,
            "breakeven_gain": breakeven, "hires_next_year": hires_next_year,
            "net_next_year": hires_next_year * (per_hire_value - per_hire_cost) - guides * C.GUIDE_COST_EUR,
            "low_gain": float(v.loc["Difference", "corrected_low"]),
            "net_next_year_low": hires_next_year * (float(v.loc["Difference", "corrected_low"]) * sdy * zbar
                                                   - per_hire_cost) - guides * C.GUIDE_COST_EUR}


def _ols(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = float(resid @ resid) / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return beta, se


def differential_prediction(df: pd.DataFrame) -> pd.DataFrame:
    """Cleary's test: does one regression line of rating on score fit both groups, or would a common line over- or
    under-predict one of them? Scores are standardised within format so the two formats share a scale."""
    h = df[df["outcome"] == "Hired"].copy()
    h["z"] = h.groupby("format")["score"].transform(lambda s: (s - s.mean()) / s.std(ddof=1))
    rows = []
    for dim, group, ref in (("gender", "F", "M"), ("age_band", "Under 30", "30-49"), ("age_band", "50+", "30-49"),
                            ("career_break", 1, 0)):
        x = h[h[dim].isin([group, ref])]
        n_group = int((x[dim] == group).sum())
        row = {"dimension": dim, "group": str(group), "reference": str(ref), "hires_group": n_group,
               "hires_reference": int((x[dim] == ref).sum())}
        if n_group < 30:
            row["reading"] = "too few hires to test"
            rows.append(row)
            continue
        g = (x[dim] == group).astype(float).to_numpy()
        z = x["z"].to_numpy()
        X = np.column_stack([np.ones(len(x)), z, g, z * g])
        beta, se = _ols(X, x["rating"].to_numpy())
        row.update({"intercept_diff": beta[2], "intercept_se": se[2], "slope_diff": beta[3], "slope_se": se[3]})
        worst = max(abs(beta[2]) / se[2], abs(beta[3]) / se[3])
        row["reading"] = "one line fits both" if worst < 1.96 else "the common line misfits one group"
        rows.append(row)
    return pd.DataFrame(rows)


def score_gaps(df: pd.DataFrame) -> pd.DataFrame:
    """Standardised mean score difference (d) between groups among everyone scored, within format, pooled."""
    rows = []
    for dim, group, ref in (("gender", "F", "M"), ("age_band", "50+", "30-49"), ("age_band", "Under 30", "30-49"),
                            ("career_break", 1, 0)):
        ds, ws = [], []
        for f in FORMATS:
            x = df[df["format"] == f]
            a, b = x.loc[x[dim] == group, "score"], x.loc[x[dim] == ref, "score"]
            sp = math.sqrt(((len(a) - 1) * a.var() + (len(b) - 1) * b.var()) / (len(a) + len(b) - 2))
            d = (a.mean() - b.mean()) / sp
            var = (len(a) + len(b)) / (len(a) * len(b)) + d * d / (2 * (len(a) + len(b)))
            ds.append(d)
            ws.append(1 / var)
        d = float(np.average(ds, weights=ws))
        se = math.sqrt(1 / sum(ws))
        x = df
        rows.append({"dimension": dim, "group": str(group), "reference": str(ref),
                     "scored_group": int((x[dim] == group).sum()), "scored_reference": int((x[dim] == ref).sum()),
                     "d": d, "low": d - 1.96 * se, "high": d + 1.96 * se})
    return pd.DataFrame(rows)


def retention(df: pd.DataFrame) -> dict:
    """Do hires who scored higher stay longer? Point-biserial correlation, within-format standardised score."""
    h = df[df["outcome"] == "Hired"].copy()
    h["z"] = h.groupby("format")["score"].transform(lambda s: (s - s.mean()) / s.std(ddof=1))
    r = float(np.corrcoef(h["z"], h["left"])[0, 1])
    se = (1 - r * r) / math.sqrt(len(h) - 1)
    rr = float(np.corrcoef(h["rating"], h["left"])[0, 1])
    return {"hires": len(h), "left": int(h["left"].sum()), "r": r, "low": r - 1.96 * se, "high": r + 1.96 * se,
            "rating_r": rr}


def run(hires_next_year: float) -> dict:
    """Everything above, written to reports/: the CSVs the report reads, and the figure."""
    import figure_validity

    apps = pd.read_csv(C.ATS, dtype={"employee_id": str})
    emp = pd.read_csv(C.SOURCE_EMPLOYEES, dtype={"employee_id": str})
    df = load()
    val = validity(df)
    rd = redraws(apps, emp)
    res = {"validity": val, "redraws": redraw_summary(rd), "differential": differential_prediction(df),
           "gaps": score_gaps(df), "retention": retention(df), "utility": utility(df, val, hires_next_year)}
    val.round(4).to_csv(C.REPORTS / "validity.csv", index=False)
    rd.round(4).to_csv(C.REPORTS / "validity_redraws.csv", index=False)
    res["redraws"].round(4).to_csv(C.REPORTS / "validity_redraws_summary.csv", index=False)
    res["differential"].round(4).to_csv(C.REPORTS / "validity_differential_prediction.csv", index=False)
    res["gaps"].round(4).to_csv(C.REPORTS / "validity_score_gaps.csv", index=False)
    pd.DataFrame([{k: round(float(v), 4) for k, v in res["utility"].items()}]).to_csv(
        C.REPORTS / "validity_utility.csv", index=False)
    pd.DataFrame([{k: round(float(v), 4) for k, v in res["retention"].items()}]).to_csv(
        C.REPORTS / "validity_retention.csv", index=False)
    figure_validity.build(rd, val)
    return res
