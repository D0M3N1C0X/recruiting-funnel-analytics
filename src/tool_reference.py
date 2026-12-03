"""
What the browser tool must compute, from Python: tests/fixtures/tool_vectors.json.

Each case names a slice of data/applications.csv (all of it, one country, one department); the JavaScript check
reads the same CSV through the tool's own column matching and parsing, takes the same slice and compares every value.
"""
import json
import math

import pandas as pd

import config as C
import fairness
import funnel

CASES = [("all", None, None), ("Italy", "country", "IT"), ("Poland", "country", "PL"),
         ("Customer Service", "department", "Customer Service"), ("Finance", "department", "Finance")]
OUT = C.ROOT / "tests" / "fixtures" / "tool_vectors.json"


def _clean(v: object) -> object:
    """NaN as null, and floats to 12 significant digits: the last bits of a p-value differ between platforms' maths
    libraries, and the JavaScript check compares to 1e-9, far coarser."""
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float):
        return None if math.isnan(v) else float(f"{v:.12g}")
    return v


def _records(df: pd.DataFrame) -> list[dict]:
    return [{k: _clean(v) for k, v in r.items()} for r in df.to_dict("records")]


def yields(apps: pd.DataFrame, by: str) -> list[dict]:
    order = {s: i for i, s in enumerate(C.STAGES)}
    f = apps["furthest_stage"].map(order)
    out = []
    for k in sorted(apps[by].dropna().unique()):
        m = apps[by] == k
        hires = int((apps.loc[m, "outcome"] == "Hired").sum())
        passed = int((f[m] > 1).sum())
        rejected = int(((apps.loc[m, "furthest_stage"] == "CV screen") & (apps.loc[m, "outcome"] == "Rejected")).sum())
        out.append({"key": k, "applicants": int(m.sum()), "hires": hires,
                    "per_hire": _clean(int(m.sum()) / hires) if hires else None,
                    "cv_pass_rate": _clean(passed / (passed + rejected)) if passed + rejected else None})
    return out


def analyse(apps: pd.DataFrame) -> dict:
    sc = fairness.screen(apps).drop(columns=["four_fifths", "significant"])
    return {"n": len(apps), "hires": int((apps["outcome"] == "Hired").sum()),
            "stages": _records(funnel.stages(apps)), "screen": _records(sc),
            "sources": yields(apps, "source"), "levels": yields(apps, "level"),
            "departments": yields(apps, "department")}


def write(apps: pd.DataFrame) -> int:
    cases = []
    for name, col, value in CASES:
        sub = apps if col is None else apps[apps[col] == value].reset_index(drop=True)
        cases.append({"name": name, "filter": None if col is None else {"column": col, "value": value},
                      "expected": analyse(sub)})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"source": "data/applications.csv", "cases": cases}, indent=1) + "\n", encoding="utf-8")
    return len(cases)


if __name__ == "__main__":
    print(f"{write(pd.read_csv(C.ATS))} cases -> {OUT.relative_to(C.ROOT)}")
