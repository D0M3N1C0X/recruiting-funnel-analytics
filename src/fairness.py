"""
Module 2 - is selection fair, and at which stage does a gap open?

At every stage, for every group, the selection rate: candidates moved on over candidates the organisation decided
on (moved on or rejected). Candidates who withdrew made their own decision, so they are left out of the
denominator; counting them as rejections would blame the employer for drop-off it did not cause.

- **The four-fifths rule.** A group whose rate is under 80% of the highest group's at that stage is flagged: the
  practical test HR and regulators have used since the US Uniform Guidelines of 1978, and the one most ATS
  dashboards show.
- **Chance.** With hundreds of candidates a four-fifths flag can still be noise, and with thousands a small gap can
  be real. Each comparison gets a two-proportion z-test against the highest group, and the p-values are adjusted
  for the number of comparisons made (Holm): three dimensions, four stages and their groups make dozens of tests,
  and at 5% each some would come up by chance alone.
- **Where it opens.** A group's overall chance of being hired is the product of its stage rates, so the ratio of
  overall chances is the product of the stage ratios: the gap can be traced to the stage that makes it.

A flag is a reason to look, not a finding of discrimination: a gap can come from what candidates bring (experience,
qualifications) and the analysis does not see that. What it does show is where to look first.
"""
import math

import pandas as pd

import config as C

DIMENSIONS = {"gender": ["F", "M"], "age_band": C.AGE_BANDS, "career_break": [0, 1]}
LABELS = {"F": "Women", "M": "Men", 0: "No career break", 1: "Career break",
          **{b: b for b in C.AGE_BANDS}}
# Where the employer decides; at the offer only the candidate does.
DECIDED_AT = ["CV screen", "Phone screen", "Interview"]
ALPHA = 0.05


def _norm_sf(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2))


def two_proportion_p(k1: int, n1: int, k2: int, n2: int) -> float:
    """Two-sided p-value for a difference between two proportions (pooled z-test)."""
    if min(n1, n2) == 0:
        return float("nan")
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return float("nan") if se == 0 else 2 * _norm_sf(abs(k1 / n1 - k2 / n2) / se)


def holm(pvalues: list[float]) -> list[float]:
    """Holm's step-down adjustment: controls the chance of any false alarm across all the tests."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adj, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adj[i] = running
    return adj


def decisions(apps: pd.DataFrame, extra: tuple[str, ...] = ()) -> pd.DataFrame:
    """One row per candidate and stage the employer decided on: passed (1) or rejected (0). Withdrawals dropped.
    ``extra`` columns (department, level, requisition) are carried along for stratified checks."""
    order = {s: i for i, s in enumerate(C.STAGES)}
    f = apps["furthest_stage"].map(order)
    withdrew = apps["outcome"].isin(["Withdrew", "Declined offer"])
    rows = []
    for s in DECIDED_AT:
        i = order[s]
        at = apps[(f >= i)]
        # passed: reached the next stage; rejected: stopped here not by their own choice
        passed = f.loc[at.index] > i
        stopped_by_employer = (f.loc[at.index] == i) & ~withdrew.loc[at.index]
        keep = passed | stopped_by_employer
        d = at.loc[keep, [*DIMENSIONS, *extra]].copy()
        d["stage"], d["passed"] = s, passed[keep].astype(int)
        rows.append(d)
    return pd.concat(rows, ignore_index=True)


def screen(apps: pd.DataFrame) -> pd.DataFrame:
    d = decisions(apps)
    out = []
    for s in DECIDED_AT:
        ds = d[d["stage"] == s]
        for dim, groups in DIMENSIONS.items():
            g = ds[ds[dim].isin(groups)].groupby(dim)["passed"].agg(["sum", "count"]).reindex(groups)
            g["rate"] = g["sum"] / g["count"]
            top = g["rate"].idxmax()
            for grp, r in g.iterrows():
                out.append({"stage": s, "dimension": dim, "group": LABELS[grp], "decided": int(r["count"]),
                            "passed": int(r["sum"]), "rate": r["rate"], "reference": LABELS[top],
                            "impact_ratio": r["rate"] / g.loc[top, "rate"],
                            "p": float("nan") if grp == top else
                            two_proportion_p(int(r["sum"]), int(r["count"]), int(g.loc[top, "sum"]),
                                             int(g.loc[top, "count"]))})
    t = pd.DataFrame(out)
    tested = t["p"].notna()
    t.loc[tested, "p_adjusted"] = holm(t.loc[tested, "p"].tolist())
    t["four_fifths"] = t["impact_ratio"] < C.FOUR_FIFTHS
    t["significant"] = t["p_adjusted"] < ALPHA
    t["verdict"] = [("Gap: below four-fifths and beyond chance" if ff and sig else
                     "Below four-fifths, within chance" if ff else
                     "Beyond chance, above four-fifths" if sig else "No gap")
                    for ff, sig in zip(t["four_fifths"], t["significant"].fillna(False), strict=True)]
    return t


def where_it_opens(apps: pd.DataFrame, dim: str, group, reference) -> pd.DataFrame:
    """The ratio of overall hire chances, group to reference, as the product of the stage ratios."""
    d = decisions(apps)
    rows, total = [], 1.0
    for s in DECIDED_AT:
        ds = d[d["stage"] == s]
        rg = ds.loc[ds[dim] == group, "passed"].mean()
        rr = ds.loc[ds[dim] == reference, "passed"].mean()
        total *= rg / rr
        rows.append({"stage": s, "ratio": rg / rr, "cumulative": total})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    a = pd.read_csv(C.ATS)
    t = screen(a)
    print(t.drop(columns=["four_fifths", "significant"]).round(3).to_string(index=False))
    print(where_it_opens(a, "age_band", "50+", "30-49").round(3))
