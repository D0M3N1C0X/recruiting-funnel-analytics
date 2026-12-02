"""
Module 1 - the funnel: how many candidates reach each stage, where they are lost, and what that means for the plan.

- **Stage by stage.** Of everyone who applied, how many reached each stage, and of those who reached a stage, how
  many went on: the pass rate recruiters steer by. Candidates stop for two different reasons, rejected or withdrew,
  and the second is the one a recruiting team can act on, so they are counted apart.
- **Yield.** Applicants per hire by department and level: the volume a requisition has to draw.
- **What the plan needs.** The strategic workforce plan calls for about 681 hires in FY2027; at this funnel's yield by
  department, that is the number of applicants the organisation has to attract next year.
- **Time to fill.** Days from a requisition opening to the hire's start, by country and department. In this
  synthetic ATS they follow the workforce plan's months by construction, so they check the plumbing, not the plan.
"""
import pandas as pd

import config as C



def plan_hires() -> pd.Series:
    """strategic-workforce-plan's FY2027 hires by department (base case, average of 2,000 simulations), from the
    copy in data/source, checked against its pinned checksum."""
    import hashlib
    if hashlib.sha256(C.SWP_HIRES.read_bytes()).hexdigest() != C.SWP_HIRES_SHA256:
        raise SystemExit(f"{C.SWP_HIRES.name} does not match its pinned checksum")
    return pd.read_csv(C.SWP_HIRES, index_col="department")["hires_fy2027"]


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    return pd.read_csv(C.ATS), pd.read_csv(C.REQUISITIONS)


def reached(apps: pd.DataFrame) -> pd.Series:
    """Candidates who reached each stage (a candidate who reached the interview also reached the screens)."""
    order = {s: i for i, s in enumerate(C.STAGES)}
    furthest = apps["furthest_stage"].map(order)
    return pd.Series({s: int((furthest >= i).sum()) for s, i in order.items()})


def stages(apps: pd.DataFrame) -> pd.DataFrame:
    """One row per stage: reached, went on, rejected there, withdrew there, and the pass rate."""
    r = reached(apps)
    rows = []
    for i, s in enumerate(C.STAGES[:-1]):
        here = apps[apps["furthest_stage"] == s]
        rows.append({"stage": s, "reached": int(r[s]), "went_on": int(r[C.STAGES[i + 1]]),
                     "rejected": int((here["outcome"].isin(["Rejected", "Not selected"])).sum()),
                     "withdrew": int((here["outcome"].isin(["Withdrew", "Declined offer"])).sum()),
                     "pass_rate": r[C.STAGES[i + 1]] / r[s] if r[s] else float("nan")})
    return pd.DataFrame(rows)


def yields(apps: pd.DataFrame, by: str) -> pd.DataFrame:
    g = apps.groupby(by)
    out = pd.DataFrame({"applicants": g.size(), "hires": g["outcome"].apply(lambda s: int((s == "Hired").sum()))})
    out["per_hire"] = out["applicants"] / out["hires"]
    return out


def plan_needs(apps: pd.DataFrame) -> pd.DataFrame:
    y = yields(apps, "department").reindex(C.DEPARTMENTS)
    y["fy2027_hires"] = plan_hires()
    y["applicants_needed"] = (y["fy2027_hires"] * y["per_hire"]).round()
    return y


def time_to_fill(reqs: pd.DataFrame) -> pd.DataFrame:
    return reqs.pivot_table(index="department", columns="country", values="days_to_fill",
                            aggfunc="median").reindex(index=C.DEPARTMENTS, columns=C.COUNTRIES)


if __name__ == "__main__":
    a, r = load()
    print(stages(a).to_string(index=False))
    print(yields(a, "level").round(1))
    print(plan_needs(a).round(1))
    print(time_to_fill(r))
