"""
Module 3 - which channels bring people who are hired and stay, and what each hire costs.

- **Yield.** Applicants per hire by channel, and the share moved on from the CV screen: how much screening a channel
  costs the recruiters.
- **Who stays.** The 859 hires are real people in the organisation's employee file, so their first months can be
  followed: who left before the end of June 2026. A hire in May has had less time to leave than a hire in July, so
  the comparison is leavers per person-year of service, not a plain share; and each channel is tested against all
  the others together, with the p-values adjusted for the five comparisons (Holm).
- **Cost per hire.** The workforce cost model's external recruitment cost per hire by country is the base every hire
  carries; on top, what the channel itself costs: the agency's fee on the hire's base pay, the referral bonus, and
  the job adverts, whose spend is shared among the hires that channel brought. The channel costs are illustrative
  (config.py); the base is the cost model's, read from its pinned config.
- **Cost per hire who stays.** A hire who leaves in the first months has to be made again: dividing the cost by the
  share who stay puts a cheap channel that loses people next to a dear one that does not.
"""
import ast
import hashlib
import math
from datetime import date

import pandas as pd

import config as C
import fairness


def wcm_cost_per_hire() -> dict[str, float]:
    """COST_PER_HIRE from workforce-cost-model's config, read as data (never executed), checked by checksum."""
    text = C.WCM_CONFIG.read_bytes()
    if hashlib.sha256(text).hexdigest() != C.WCM_SHA256:
        raise SystemExit(f"{C.WCM_CONFIG.name} does not match its pinned checksum")
    for node in ast.parse(text.decode("utf-8")).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "COST_PER_HIRE" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit("COST_PER_HIRE not found in the workforce cost model's config")


def hires(apps: pd.DataFrame) -> pd.DataFrame:
    """The hires with their channel, joined to the employee file: base pay, and whether and when they left."""
    emp = pd.read_csv(C.SOURCE_EMPLOYEES, dtype={"exit_date": str})
    h = apps.loc[apps["outcome"] == "Hired", ["employee_id", "source", "country", "department", "level"]]
    h = h.merge(emp[["employee_id", "hire_date", "exit_date", "base_salary_eur"]], on="employee_id", how="left")
    end = C.FY_END.isoformat()
    h["left"] = h["exit_date"].fillna("").between("0", end) & (h["exit_date"].fillna("") != "")
    stop = h["exit_date"].where(h["left"], end)
    h["years"] = [(date.fromisoformat(s) - date.fromisoformat(a)).days / 365.25 for a, s in
                  zip(h["hire_date"], stop, strict=True)]
    return h


def _rate_p(k1: int, t1: float, k2: int, t2: float) -> float:
    """Two-sided p-value for two event rates (events over exposure), conditional binomial test on the counts:
    given k1 + k2 events, k1 follows a binomial with p = t1 / (t1 + t2) if the rates are equal."""
    n, p = k1 + k2, t1 / (t1 + t2)
    if n == 0:
        return 1.0
    pmf = [math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    return min(1.0, sum(x for x in pmf if x <= pmf[k1] * (1 + 1e-9)))


def quality(apps: pd.DataFrame) -> pd.DataFrame:
    h = hires(apps)
    order = {s: i for i, s in enumerate(C.STAGES)}
    f = apps["furthest_stage"].map(order)
    rows = []
    for s in C.SOURCES:
        a = apps[apps["source"] == s]
        hs = h[h["source"] == s]
        rest = h[h["source"] != s]
        decided = ((f[a.index] > 1) | ((f[a.index] == 1) & (a["outcome"] == "Rejected"))).sum()
        rows.append({"source": s, "applicants": len(a), "hires": len(hs),
                     "applicants_per_hire": len(a) / len(hs) if len(hs) else float("nan"),
                     "cv_pass_rate": (f[a.index] > 1).sum() / decided,
                     "left": int(hs["left"].sum()), "person_years": hs["years"].sum(),
                     "leave_rate": hs["left"].sum() / hs["years"].sum(),
                     "rate_others": rest["left"].sum() / rest["years"].sum(),
                     "p": _rate_p(int(hs["left"].sum()), hs["years"].sum(), int(rest["left"].sum()),
                                  rest["years"].sum())})
    t = pd.DataFrame(rows)
    t["rate_ratio"] = t["leave_rate"] / t["rate_others"]
    # 95% interval for the ratio of two rates, on the log scale (Wald, with Poisson counts)
    rest_left = t["left"].sum() - t["left"]
    se = (1 / t["left"] + 1 / rest_left) ** 0.5
    t["ratio_low"], t["ratio_high"] = t["rate_ratio"] * (-1.96 * se).map(math.exp), \
        t["rate_ratio"] * (1.96 * se).map(math.exp)
    t["p_adjusted"] = fairness.holm(t["p"].tolist())
    return t


def costs(apps: pd.DataFrame, reqs: pd.DataFrame) -> pd.DataFrame:
    """Cost per hire by channel: the cost model's base by country plus the channel's own cost."""
    h = hires(apps)
    base = wcm_cost_per_hire()
    h["base_cost"] = h["country"].map(base)
    h["channel_cost"] = 0.0
    h.loc[h["source"] == "Agency", "channel_cost"] = C.AGENCY_FEE * h["base_salary_eur"]
    h.loc[h["source"] == "Referral", "channel_cost"] = C.REFERRAL_BONUS
    for s, per_req in C.AD_COST.items():          # every requisition is advertised on both; the spend is shared
        n = (h["source"] == s).sum()
        h.loc[h["source"] == s, "channel_cost"] = per_req * len(reqs) / n
    h["cost"] = h["base_cost"] + h["channel_cost"]
    g = h.groupby("source")
    t = pd.DataFrame({"hires": g.size(), "base_cost": g["base_cost"].mean(), "channel_cost": g["channel_cost"].mean(),
                      "cost_per_hire": g["cost"].mean(), "total": g["cost"].sum(),
                      "stayed_to_june": 1 - g["left"].mean()}).reindex(C.SOURCES)
    t["cost_per_hire_who_stayed"] = t["cost_per_hire"] / t["stayed_to_june"]
    return t


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    a, r = pd.read_csv(C.ATS), pd.read_csv(C.REQUISITIONS)
    print(quality(a).round(3).to_string(index=False))
    print(costs(a, r).round(0).to_string())
