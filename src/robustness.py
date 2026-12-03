"""
Module 4 - would the findings survive the questions a sceptical colleague asks?

- **Is it composition?** 50+ candidates apply more often for senior roles and for some departments; if those were
  simply harder to pass, a crude comparison would show a gap that is not about age. The Cochran-Mantel-Haenszel test
  compares groups *within* each department and level and pools the result: a gap that survives it is not explained
  by where people applied.
- **Could the screen have seen a gap at all?** A "no gap" on 52 decisions means little. For every comparison, the
  smallest impact ratio the screen would catch four times in five (80% power) at the significance level Holm's
  adjustment leaves for the first test: the honest reading of a reassuring result.
- **How often does the screen cry wolf?** The protected characteristics are shuffled across candidates, which
  breaks any real link with selection, and the whole screen is rerun: the share of shuffles that flag a gap is the
  screen's false alarm rate in practice, to be compared with the 5% it promises.
- **How long until a channel can be judged?** The leavers each channel's hires would need before a rate ratio of 1.5
  is visible against the others.
"""
import math
from statistics import NormalDist

import numpy as np
import pandas as pd

import config as C
import fairness

Z = NormalDist()
STRATA = ("department", "level")
SHUFFLES = 200
POWER = 0.80


def cmh(d: pd.DataFrame, dim: str, group, reference) -> dict:
    """Mantel-Haenszel common odds ratio and the CMH test (continuity corrected) for group vs reference, within
    strata. d: decisions with the dimension, 'passed' and the strata columns."""
    d = d[d[dim].isin([group, reference])]
    num = den = a_sum = e_sum = v_sum = 0.0
    strata = 0
    for _, s in d.groupby(list(STRATA)):
        g = s[dim] == group
        a, b = int(s.loc[g, "passed"].sum()), int(g.sum() - s.loc[g, "passed"].sum())
        c, dd = int(s.loc[~g, "passed"].sum()), int((~g).sum() - s.loc[~g, "passed"].sum())
        n = a + b + c + dd
        if n < 2 or (a + b) == 0 or (c + dd) == 0:
            continue
        strata += 1
        num += a * dd / n
        den += b * c / n
        m1, n1 = a + c, a + b
        a_sum += a
        e_sum += n1 * m1 / n
        v_sum += n1 * (n - n1) * m1 * (n - m1) / (n * n * (n - 1)) if n > 1 else 0
    stat = max(0.0, abs(a_sum - e_sum) - 0.5) ** 2 / v_sum if v_sum > 0 else float("nan")
    p = math.erfc(math.sqrt(stat / 2)) if stat == stat else float("nan")      # chi-square, 1 df
    return {"strata": strata, "mh_odds_ratio": num / den if den else float("nan"), "p": p}


def stratified(apps: pd.DataFrame) -> pd.DataFrame:
    """Every comparison of the screen, crude and within department and level."""
    t = fairness.screen(apps)
    d = fairness.decisions(apps, extra=STRATA)
    back = {v: k for k, v in fairness.LABELS.items()}
    rows = []
    for r in t[t["p"].notna()].itertuples():
        ds = d[d["stage"] == r.stage]
        crude = ds[ds[r.dimension].isin([back[r.group], back[r.reference]])]
        g = crude[r.dimension] == back[r.group]
        a, b = crude.loc[g, "passed"].sum(), (~crude.loc[g, "passed"].astype(bool)).sum()
        c, dd = crude.loc[~g, "passed"].sum(), (~crude.loc[~g, "passed"].astype(bool)).sum()
        m = cmh(ds, r.dimension, back[r.group], back[r.reference])
        rows.append({"stage": r.stage, "group": r.group, "reference": r.reference, "crude_odds_ratio": a * dd / (b * c),
                     "mh_odds_ratio": m["mh_odds_ratio"], "strata": m["strata"], "p": m["p"]})
    out = pd.DataFrame(rows)
    out["p_adjusted"] = fairness.holm(out["p"].tolist())
    out["survives"] = out["p_adjusted"] < fairness.ALPHA
    return out


def detectable_ratio(n_g: int, n_ref: int, p_ref: float, alpha: float, power: float = POWER) -> float:
    """Smallest impact ratio (< 1) a two-sided two-proportion z-test detects with this power."""
    za = Z.inv_cdf(1 - alpha / 2)

    def achieved(r: float) -> float:
        p1 = r * p_ref
        pbar = (p1 * n_g + p_ref * n_ref) / (n_g + n_ref)
        se0 = math.sqrt(pbar * (1 - pbar) * (1 / n_g + 1 / n_ref))
        se1 = math.sqrt(p1 * (1 - p1) / n_g + p_ref * (1 - p_ref) / n_ref)
        return Z.cdf((abs(p_ref - p1) - za * se0) / se1)

    lo, hi = 1e-6, 1.0
    if achieved(lo) < power:
        return float("nan")                         # even a ratio of zero would not be detected reliably
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if achieved(mid) >= power else (lo, mid)
    return lo


def power_table(apps: pd.DataFrame) -> pd.DataFrame:
    t = fairness.screen(apps)
    m = int(t["p"].notna().sum())
    alpha = fairness.ALPHA / m                     # the bar the first (smallest) p-value must clear under Holm
    rows = []
    for (stage, _dim), blk in t.groupby(["stage", "dimension"], sort=False):
        ref = blk[blk["p"].isna()].iloc[0]
        for r in blk[blk["p"].notna()].itertuples():
            mdr = detectable_ratio(r.decided, int(ref["decided"]), float(ref["rate"]), alpha)
            rows.append({"stage": stage, "group": r.group, "decided": r.decided, "reference": ref["group"],
                         "reference_decided": int(ref["decided"]), "impact_ratio": r.impact_ratio,
                         "detectable_ratio": mdr,
                         "reading": ("could not see even a large gap" if mdr != mdr or round(mdr, 2) < 0.6
                                     else "would see a four-fifths gap" if round(mdr, 2) >= C.FOUR_FIFTHS
                                     else "would see only a gap larger than four-fifths")})
    return pd.DataFrame(rows)


def false_alarms(apps: pd.DataFrame, shuffles: int = SHUFFLES, seed: int = C.SEED) -> dict:
    """Shuffle the three characteristics together across candidates and rerun the screen."""
    rng = np.random.default_rng(seed)
    cols = list(fairness.DIMENSIONS)
    any_gap = any_flag = any_ff = 0
    for _ in range(shuffles):
        a = apps.copy()
        a[cols] = apps[cols].to_numpy()[rng.permutation(len(apps))]
        t = fairness.screen(a)
        any_gap += bool(t["verdict"].str.startswith("Gap").any())
        any_flag += bool((t["verdict"] != "No gap").any())
        any_ff += bool(t["four_fifths"].any())
    return {"shuffles": shuffles, "screen_gap": any_gap / shuffles, "any_flag": any_flag / shuffles,
            "four_fifths_alone": any_ff / shuffles}


def channel_horizon(q: pd.DataFrame, ratio: float = 1.5) -> pd.DataFrame:
    """Leavers a channel's hires need before a rate ratio of `ratio` against the rest is detectable (80% power,
    5% two-sided), and how many years of hiring at this year's volume that takes."""
    za, zb = Z.inv_cdf(0.975), Z.inv_cdf(POWER)
    rows = []
    total = q["left"].sum()
    for r in q.itertuples():
        share = r.left / total                      # the channel's share of leavers at this year's mix
        # se(log RR) = sqrt(1/k1 + 1/k2); with k1 = s*K and k2 = (1-s)*K, solve for K
        need = (za + zb) ** 2 * (1 / share + 1 / (1 - share)) / math.log(ratio) ** 2
        rows.append({"source": r.source, "leavers_now": int(r.left), "leavers_needed": need * share,
                     "years_of_hiring": need / total})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    a = pd.read_csv(C.ATS)
    print(stratified(a).round(4).to_string(index=False))
    print(power_table(a).round(3).to_string(index=False))
    import sources
    print(channel_horizon(sources.quality(a)).round(1).to_string(index=False))
    import time
    t0 = time.time()
    print(false_alarms(a), time.time() - t0)
