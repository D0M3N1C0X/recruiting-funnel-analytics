"""
The job-search funnel: the same questions as the rest of this repository, asked from the other side of the table.

A person looking for work keeps one row per application, the way job-search-agent's `jsa export` writes it: how far
it got, how it ended, the channel used, where the posting came from, the country, and when the employer first
answered. This module reads those rows and says where the applications stop, which channels bring a reply or an
interview, and whether a difference is large enough to act on or still too small to tell.

It is the reference for the browser page web/job-search.html: web/job_search.js is a line-by-line twin, and
tests/js/check_job_search.mjs recomputes every case this module wrote to tests/fixtures/job_search_vectors.json.
Standard library only, so the page's arithmetic has nothing hidden behind it.
"""
from __future__ import annotations

import csv
import json
import math
import re
from datetime import date
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "job_search_sample.csv"
VECTORS = ROOT / "tests" / "fixtures" / "job_search_vectors.json"

# job-search-agent's statuses, in the order an application moves through them.
STAGES = ["shortlisted", "drafted", "ready", "submitted", "screening", "interview", "offer"]
SENT = STAGES.index("submitted")
FUNNEL = ["submitted", "screening", "interview"]          # the steps the employer decides on
OUTCOMES = ["open", "offer", "rejected", "withdrawn", "ghosted"]
CLOSED = {"rejected", "withdrawn", "ghosted"}
DIMENSIONS = ["channel", "source", "country", "track"]
MIN_GROUP = 10            # fewer applications than this, on either side of a comparison, is too few to tell
LONG_WAIT_DAYS = 30       # an application with no answer for this long is, in practice, a silence
Z95 = 1.959963984540054
ALPHA = 0.05

STAGE_OF = {
    **{s: s for s in STAGES},
    "saved": "shortlisted", "wishlist": "shortlisted", "salvata": "shortlisted",
    "draft": "drafted", "bozza": "drafted", "pronta": "ready",
    "applied": "submitted", "sent": "submitted", "inviata": "submitted",
    "phone screen": "screening", "recruiter call": "screening", "assessment": "screening",
    "interviewing": "interview", "colloquio": "interview",
    "hired": "offer", "accepted": "offer", "offerta": "offer",
}
OUTCOME_OF = {
    **{o: o for o in OUTCOMES},
    "": "open", "pending": "open", "active": "open", "in corso": "open", "aperta": "open",
    "hired": "offer", "accepted": "offer", "offerta": "offer",
    "scartata": "rejected", "respinta": "rejected",
    "withdrew": "withdrawn", "ritirata": "withdrawn",
    "no reply": "ghosted", "no response": "ghosted", "nessuna risposta": "ghosted",
}
# Column names the page recognises, beyond the field's own name. Same list as FIELDS in web/job_search.js.
FIELDS = [
    ("furthest_stage", True, ["stage", "status", "stato", "fase"]),
    ("outcome", False, ["result", "esito"]),
    ("channel", False, ["applied_via", "canale"]),
    ("source", False, ["board", "site", "fonte"]),
    ("country", False, ["paese", "nazione"]),
    ("track", False, ["role_family", "profilo", "ruolo"]),
    ("submitted_at", False, ["applied_at", "applied_on", "date_applied", "data_invio"]),
    ("first_reply_at", False, ["replied_at", "first_response", "data_risposta"]),
]

_DATE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")
# Day first: what Excel in Europe writes when it saves a CSV.
_EUROPEAN = re.compile(r"(\d{1,2})[./-](\d{1,2})[./-](\d{4})(?!\d)")


def _norm(v: object) -> str:
    return re.sub(r"\s+", " ", str("" if v is None else v).strip().lower())


def _text(v: object) -> str | None:
    s = None if v is None else str(v).strip()
    return s or None


def _date(v: object) -> date | None:
    text = str("" if v is None else v).strip()
    m, european = _DATE.match(text), _EUROPEAN.match(text)
    if not (m or european):
        return None
    y, mo, d = (m[1], m[2], m[3]) if m else (european[3], european[2], european[1])
    try:
        return date(int(y), int(mo), int(d))
    except ValueError:
        return None


def canonical_row(r: dict) -> dict:
    """One row of a tracker, as {"row": ...} or {"error": {"field", "value"}}. A field the file lacks is None."""
    raw_stage, raw_outcome = r.get("furthest_stage"), r.get("outcome")
    stage, outcome, assumed = STAGE_OF.get(_norm(raw_stage)), None, False
    if raw_outcome is None:
        # One status column only: a closed status says how it ended but not where.
        o = OUTCOME_OF.get(_norm(raw_stage))
        if stage is None and o in CLOSED:
            stage, outcome, assumed = "submitted", o, True
        elif stage is not None:
            outcome = "offer" if stage == "offer" else "open"
    else:
        outcome = OUTCOME_OF.get(_norm(raw_outcome))
        if outcome is None:
            return {"error": {"field": "outcome", "value": raw_outcome}}
        if stage is None and _norm(raw_stage) == "" and outcome in CLOSED:
            stage, assumed = "submitted", True
    if stage is None:
        return {"error": {"field": "furthest_stage", "value": raw_stage}}
    if outcome == "offer":
        stage = "offer"
    return {"row": {
        "stage": stage, "outcome": outcome, "assumed": assumed,
        **{d: _text(r.get(d)) for d in DIMENSIONS},
        "submitted_at": _date(r.get("submitted_at")), "first_reply_at": _date(r.get("first_reply_at")),
    }}


def _i(stage: str) -> int:
    return STAGES.index(stage)


def wilson(k: int, n: int) -> tuple[float | None, float | None]:
    if n == 0:
        return None, None
    p, z2 = k / n, Z95 * Z95
    centre = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = Z95 * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return centre - half, centre + half


def _heard(r: dict) -> bool:
    return _i(r["stage"]) > SENT or r["outcome"] == "rejected"


def _waiting(r: dict) -> bool:
    return r["stage"] == "submitted" and r["outcome"] == "open"


def _days(r: dict) -> int | None:
    if r["submitted_at"] is None or r["first_reply_at"] is None:
        return None
    d = (r["first_reply_at"] - r["submitted_at"]).days
    return d if d >= 0 else None


def _median(xs: list[int]) -> float | None:
    return float(median(xs)) if xs else None


def _rate(k: int, n: int) -> float | None:
    return k / n if n else None


def _summary(sent: list[dict]) -> dict:
    heard = sum(_heard(r) for r in sent)
    settled = len(sent) - sum(_waiting(r) for r in sent)
    interviews = sum(_i(r["stage"]) >= _i("interview") for r in sent)
    offers = sum(r["stage"] == "offer" for r in sent)
    low, high = wilson(interviews, len(sent))
    return {"sent": len(sent), "heard_back": heard, "settled": settled, "reply_rate": _rate(heard, settled),
            "interviews": interviews, "interview_rate": _rate(interviews, len(sent)), "ci_low": low, "ci_high": high,
            "offers": offers, "reply_days_median": _median([d for r in sent if (d := _days(r)) is not None])}


def stages(sent: list[dict]) -> list[dict]:
    out = []
    for s in FUNNEL:
        i = _i(s)
        reached = [r for r in sent if _i(r["stage"]) >= i]
        here = [r for r in reached if r["stage"] == s]
        went_on = len(reached) - len(here)
        n = {o: sum(r["outcome"] == o for r in here) for o in OUTCOMES}
        out.append({"stage": s, "reached": len(reached), "went_on": went_on, "rejected": n["rejected"],
                    "ghosted": n["ghosted"], "withdrew": n["withdrawn"], "open": n["open"],
                    "pass_rate": _rate(went_on, len(reached) - n["open"] - n["withdrawn"])})
    return out


def _log_factorial(n: int) -> float:
    return sum(math.log(i) for i in range(2, n + 1))


def fisher(k1: int, n1: int, k2: int, n2: int) -> float:
    """Two-sided Fisher exact test of k1/n1 against k2/n2: exact at the small counts of one person's job search,
    where the normal approximation the employer-side screen uses would not hold."""
    k, n = k1 + k2, n1 + n2
    base = _log_factorial(k) + _log_factorial(n - k) + _log_factorial(n1) + _log_factorial(n2) - _log_factorial(n)

    def p(x: int) -> float:
        return math.exp(base - _log_factorial(x) - _log_factorial(k - x) - _log_factorial(n1 - x)
                        - _log_factorial(n2 - k + x))
    observed = p(k1)
    return min(1.0, sum(q for x in range(max(0, k - n2), min(k, n1) + 1) if (q := p(x)) <= observed * (1 + 1e-7)))


def holm(ps: list[float]) -> list[float]:
    order = sorted(range(len(ps)), key=lambda i: (ps[i], i))
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def groups(sent: list[dict], dim: str) -> list[dict]:
    """Each value of a column against all the others: is its interview rate higher or lower beyond chance?

    Fisher's exact test for each value, adjusted for the number of values compared (Holm), because with five
    channels one would cross 5% by chance one time in five. Fewer than MIN_GROUP applications on either side is
    reported as too few to tell rather than tested.
    """
    known = [r for r in sent if r[dim] is not None]
    out = []
    for key in sorted({r[dim] for r in known}):
        mine = [r for r in known if r[dim] == key]
        rest = [r for r in known if r[dim] != key]
        g = {"key": key, **_summary(mine)}
        k_rest = sum(_i(r["stage"]) >= _i("interview") for r in rest)
        g["rest_rate"] = _rate(k_rest, len(rest))
        tested = len(mine) >= MIN_GROUP and len(rest) >= MIN_GROUP
        g["p"] = fisher(g["interviews"], len(mine), k_rest, len(rest)) if tested else None
        out.append(g)
    tested = [g for g in out if g["p"] is not None]
    for g, a in zip(tested, holm([g["p"] for g in tested]), strict=True):
        g["p_adjusted"] = a
    for g in out:
        g.setdefault("p_adjusted", None)
        if g["p"] is None:
            g["reading"] = "too_few"
        elif g["p_adjusted"] < ALPHA:
            g["reading"] = "higher" if g["interview_rate"] > g["rest_rate"] else "lower"
        else:
            g["reading"] = "no_clear_difference"
    return out


def analyse(rows: list[dict]) -> dict:
    sent = [r for r in rows if _i(r["stage"]) >= SENT]
    before = [r for r in rows if _i(r["stage"]) < SENT]
    dates = [d for r in rows for d in (r["submitted_at"], r["first_reply_at"]) if d is not None]
    as_of = max(dates) if dates else None
    long_wait = sum(1 for r in sent if _waiting(r) and r["first_reply_at"] is None and r["submitted_at"] is not None
                    and as_of is not None and (as_of - r["submitted_at"]).days >= LONG_WAIT_DAYS)
    days = [d for r in sent if (d := _days(r)) is not None]
    return {
        "n": len(rows), "assumed": sum(r["assumed"] for r in rows),
        "preparing": sum(r["outcome"] == "open" for r in before),
        "dropped_before_sending": sum(r["outcome"] != "open" for r in before),
        "as_of": as_of.isoformat() if as_of else None,
        "summary": _summary(sent),
        "waiting": sum(_waiting(r) for r in sent), "long_wait": long_wait,
        "ghosted": sum(r["outcome"] == "ghosted" for r in sent),
        "reply_days": {"count": len(days), "median": _median(days)},
        "stages": stages(sent),
        "groups": {d: groups(sent, d) for d in DIMENSIONS if any(r[d] is not None for r in sent)},
    }


# ---------------------------------------------------------------- reading a file and writing the test vectors
def match_columns(headers: list[str]) -> dict[str, str]:
    """Same rule as matchColumns in web/design/table.js: a header matches a field's name or one of its aliases."""
    def key(s: str) -> str:
        return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
    by = {key(h): h for h in headers}
    out = {}
    for field, _, aliases in FIELDS:
        hit = next((by[key(a)] for a in [field, *aliases] if key(a) in by), None)
        if hit:
            out[field] = hit
    return out


def read(path: Path = SAMPLE) -> tuple[list[dict], list[dict]]:
    """Raw rows of a tracker export, and the same rows read through the column matching and canonical_row."""
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        raw = list(reader)
        mapping = match_columns(reader.fieldnames or [])
    rows = []
    for i, r in enumerate(raw):
        x = canonical_row({field: r[col] for field, col in mapping.items()})
        if "error" in x:
            raise ValueError(f"row {i + 2}: {x['error']}")
        rows.append(x["row"])
    return raw, rows


CASES = [("all", None, None), ("Italy", "country", "IT"), ("Poland", "country", "PL"),
         ("People analytics", "track", "people_analytics")]


def _clean(v: object) -> object:
    if isinstance(v, dict):
        return {k: _clean(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_clean(x) for x in v]
    if isinstance(v, float):
        return float(f"{v:.12g}")
    return v


def write(path: Path = SAMPLE) -> int:
    raw, rows = read(path)
    cases = []
    for name, col, value in CASES:
        sub = rows if col is None else [r for r, x in zip(rows, raw, strict=True) if x[col] == value]
        cases.append({"name": name, "filter": None if col is None else {"column": col, "value": value},
                      "expected": _clean(analyse(sub))})
    VECTORS.parent.mkdir(parents=True, exist_ok=True)
    VECTORS.write_text(json.dumps({"source": "data/job_search_sample.csv", "cases": cases}, indent=1) + "\n",
                       encoding="utf-8")
    return len(cases)


if __name__ == "__main__":
    print(f"{write()} cases -> {VECTORS.relative_to(ROOT)}")
