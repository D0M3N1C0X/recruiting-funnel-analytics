"""
The same questions on the real labour market of the four countries, from Eurostat's published statistics.

1. **The four-fifths rule on real hiring.** Of the people unemployed in one quarter, the share employed in the next
   is a job-finding rate: the labour market's selection rate. Women's against men's, by country, read the way
   section 2 reads a stage. Published aggregates carry no sample size, so only half of section 2's test can run on
   them: the ratio, not the test of chance. How often the ratio crosses four-fifths in a single quarter, against a
   year's average, shows why the half that is missing matters.
2. **Age.** Eurostat publishes no job-finding rate by age. The nearest figure is how long unemployed people have
   been looking: the share out of work for less than a year, aged 50-64 against 25-49. It cannot say whether any
   employer screens older candidates out; it says whether older job-seekers stay out of work longer.
3. **How hard each market is to hire in.** Unemployment rate over job vacancy rate: unemployed people per vacancy,
   up to the difference in the two rates' denominators. The synthetic ATS gives every country about the same number
   of applicants per hire; the real markets do not.

Reads only the snapshots in data/public/eurostat (written by src/fetch_eurostat.py), checked against their pinned
checksums. Stdlib JSON-stat reader.
"""
import hashlib
import json

import pandas as pd

import config as C

FLOWS_FROM = "2010-Q2"        # quarters before this are missing in most of the four countries
AGE_YEAR = "2025"
UNDER_A_YEAR = ("M_LT1", "M1-2", "M3-5", "M6-11")
YOUNGER, OLDER = "Y25-49", "Y50-64"


def verify() -> None:
    for name, digest in C.PUBLIC_SHA256.items():
        got = hashlib.sha256((C.EUROSTAT / f"{name}.json").read_bytes()).hexdigest()
        if got != digest:
            raise SystemExit(f"{name}.json does not match the pinned checksum: refresh config.PUBLIC_SHA256")


def read(name: str) -> dict[tuple[str, ...], float]:
    """A JSON-stat 2.0 snapshot as {(category of each dimension, in order): value}."""
    d = json.loads((C.EUROSTAT / f"{name}.json").read_text(encoding="utf-8"))
    ids, sizes = d["id"], d["size"]
    labels = []
    for dim in ids:
        index = d["dimension"][dim]["category"]["index"]
        labels.append(sorted(index, key=index.get) if isinstance(index, dict) else list(index))
    out = {}
    for key, value in d["value"].items():
        k, coords = int(key), []
        for size in reversed(sizes):
            coords.append(k % size)
            k //= size
        coords.reverse()
        out[tuple(labels[i][c] for i, c in enumerate(coords))] = value
    return out


def _series(cells: dict, geo: str, *fixed: str) -> dict[str, float]:
    """One country's time series, from cells keyed (..., geo, time) holding every category in `fixed`."""
    return dict(sorted((k[-1], v) for k, v in cells.items() if k[-2] == geo and all(f in k[:-2] for f in fixed)))


def job_finding_ratios(country: str) -> pd.DataFrame:
    """Per quarter from FLOWS_FROM: women's and men's job-finding rates (%), their ratio, and the ratio of the last
    four quarters' averages (NaN until four quarters are in)."""
    cells = read("lfsi_long_q")
    w, m = _series(cells, country, "F"), _series(cells, country, "M")
    q = [x for x in w if x in m and x >= FLOWS_FROM]
    t = pd.DataFrame({"women": [w[x] for x in q], "men": [m[x] for x in q]}, index=q)
    # every calendar quarter in the span, so a quarter Eurostat does not publish (2021-Q1 in Italy and Poland, the
    # break of the new survey regulation) leaves a gap instead of joining two years into one window
    full = [f"{y}-Q{n}" for y in range(int(q[0][:4]), int(q[-1][:4]) + 1) for n in range(1, 5)]
    t = t.reindex([x for x in full if q[0] <= x <= q[-1]])
    t["ratio"] = t["women"] / t["men"]
    t["ratio_4q"] = t["women"].rolling(4).mean() / t["men"].rolling(4).mean()
    return t.dropna(subset=["ratio"])


def gender(apps_countries=C.COUNTRIES) -> pd.DataFrame:
    rows = []
    for c in apps_countries:
        t = job_finding_ratios(c)
        last = t.iloc[-4:]
        rows.append({"country": c, "first": t.index[0], "from": last.index[0], "to": last.index[-1],
                     "women": last["women"].mean(), "men": last["men"].mean(),
                     "ratio": last["women"].mean() / last["men"].mean(),
                     "quarters": len(t), "below_quarter": int((t["ratio"] < C.FOUR_FIFTHS).sum()),
                     "years": int(t["ratio_4q"].notna().sum()),
                     "below_year": int((t["ratio_4q"] < C.FOUR_FIFTHS).sum()),
                     "lowest": t["ratio"].min(), "highest": t["ratio"].max()})
    return pd.DataFrame(rows).set_index("country")


def age() -> pd.DataFrame:
    cells = read("lfsa_ugad")
    rows = []
    for c in [*C.COUNTRIES, "EU27_2020"]:
        share = {}
        for band in (YOUNGER, OLDER):
            total = cells[("A", "THS_PER", "T", band, "TOTAL", c, AGE_YEAR)]
            share[band] = sum(cells.get(("A", "THS_PER", "T", band, d, c, AGE_YEAR), 0.0) for d in UNDER_A_YEAR) / total
        rows.append({"country": c, "younger": share[YOUNGER], "older": share[OLDER],
                     "ratio": share[OLDER] / share[YOUNGER]})
    return pd.DataFrame(rows).set_index("country")


def slack(apps: pd.DataFrame) -> pd.DataFrame:
    """Unemployment rate over vacancy rate, averaged over the last four quarters both have, next to the ATS's
    applicants per hire."""
    jvr, une = read("jvs_q_nace2"), read("une_rt_q")
    per_hire = apps.groupby("country").agg(apps=("application", "size"),
                                           hires=("outcome", lambda s: int((s == "Hired").sum())))
    rows = []
    for c in C.COUNTRIES:
        v = _series(jvr, c, "TOTAL")
        u = _series(une, c)
        q = [x for x in v if x in u][-4:]
        rows.append({"country": c, "from": q[0], "to": q[-1], "unemployment": sum(u[x] for x in q) / 4,
                     "vacancy": sum(v[x] for x in q) / 4,
                     "per_hire": per_hire.loc[c, "apps"] / per_hire.loc[c, "hires"]})
    t = pd.DataFrame(rows).set_index("country")
    t["unemployed_per_vacancy"] = t["unemployment"] / t["vacancy"]
    return t


def run(apps: pd.DataFrame) -> dict:
    verify()
    return {"gender": gender(), "age": age(), "slack": slack(apps),
            "sources": (C.EUROSTAT / "SOURCES.tsv").read_text(encoding="utf-8")}


if __name__ == "__main__":
    out = run(pd.read_csv(C.ATS))
    pd.set_option("display.width", 200)
    for k in ("gender", "age", "slack"):
        print(out[k].round(3), "\n")
