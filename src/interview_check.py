"""
Do a company's own interviews pick the people who go on to do the job well? The arithmetic of the Interview check
page (web/), in plain Python: web/interview.js is its twin, compared with it on every change (tests/js/).

validity.py answers the question for Velatura, with a planted truth and a bootstrap. This module answers it for whoever
loads a file, so it has to work with thirty hires, say when it cannot tell, and give the same digits in a browser.

A candidate is a dict: score (the mean of the scorecards), criteria {name: mean mark}, method, hired, passed, result
(how the hire turned out: a rating, or 1 / 0 for still here after a year), and the columns to compare within.
"""
import math
from collections import defaultdict

Z95, Z80 = 1.959963984540054, 0.8416212335729143
MIN_HIRES = 10          # below this no correlation is shown
MIN_GROUP = 10          # below this a group's pass rate is not compared
SMALL_SHARE = 0.02      # a group under 2% of the candidates is never the one the others are measured against
MIN_LINE = 30           # below this a group is too small to ask whether the score predicts alike for it
MIN_TWICE = 20          # candidates seen by two interviewers before their agreement is read
LITTLE = 0.10           # an interval that ends below this rules out any link worth having
FOUR_FIFTHS, ALPHA = 0.8, 0.05


def mean(xs: list) -> float:
    return sum(xs) / len(xs)


def _two_sided(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2))


# ---- one correlation, and what range restriction hides of it -----------------------------------------------------
def spread(xs: list, groups: list) -> tuple[list, int]:
    """Each value minus the mean of its group, and the degrees of freedom left."""
    seen = defaultdict(list)
    for x, g in zip(xs, groups, strict=True):
        seen[g].append(x)
    centre = {g: mean(v) for g, v in seen.items()}
    return [x - centre[g] for x, g in zip(xs, groups, strict=True)], len(xs) - len(seen)


def _sd(dev: list, df: int) -> float:
    return math.sqrt(sum(d * d for d in dev) / df) if df > 0 else 0.0


def correlation(a: list, b: list) -> float | None:
    sab = sum(x * y for x, y in zip(a, b, strict=True))
    saa, sbb = sum(x * x for x in a), sum(y * y for y in b)
    return None if saa <= 1e-12 or sbb <= 1e-12 else max(-1.0, min(1.0, sab / math.sqrt(saa * sbb)))


def fisher_interval(r: float, df: int) -> tuple[float, float]:
    """95% interval of a correlation from df + 1 effective observations."""
    if abs(r) >= 1 or df < 3:
        return -1.0, 1.0
    half = Z95 / math.sqrt(df - 2)
    return math.tanh(math.atanh(r) - half), math.tanh(math.atanh(r) + half)


def undo(r: float, u: float | None) -> float:
    """Thorndike's Case II: the correlation among everyone interviewed, from the one among hires. u is how much of the
    spread in scores the hires keep. Nothing to undo when u is unknown or the hires vary as much as the others."""
    return r if u is None or u >= 1 else (r / u) / math.sqrt(1 + r * r * (1 / (u * u) - 1))


def shrink(big: float, u: float | None) -> float:
    """The way back: what a correlation of `big` among everyone interviewed looks like among hires."""
    return big if u is None or u >= 1 else big * u / math.sqrt(1 + big * big * (u * u - 1))


def verdict(lo: float, hi: float) -> str:
    return "against" if hi < 0 else "yes" if lo > 0 else "no" if hi < LITTLE else "unsure"


def validity(people: list, within: str | None = None, value: str = "score") -> dict:
    """How well a score goes with the result. within: compare people only inside the same department, role or level."""
    pool = [p for p in people if p.get(value) is not None]
    hires = [p for p in pool if p["hired"] and p.get("result") is not None]
    out = {"scored": len(pool), "hires": len(hires), "naive": None, "u": None, "link": None, "lo": None, "hi": None,
           "p": None, "zbar": None, "verdict": "few"}
    if len(hires) < MIN_HIRES:
        return out
    def group(rows: list) -> list:
        return [str(p.get(within) or "") if within else "" for p in rows]
    s, df = spread([p[value] for p in hires], group(hires))
    y, _ = spread([p["result"] for p in hires], group(hires))
    r = correlation(s, y) if df >= MIN_HIRES - 1 else None
    if r is None:
        return {**out, "verdict": "few" if df < MIN_HIRES - 1 else "flat"}
    lo, hi = fisher_interval(r, df)
    everyone, df_all = spread([p[value] for p in pool], group(pool))
    if len(pool) - len(hires) >= MIN_HIRES:
        sd = _sd(everyone, df_all)
        out["u"] = _sd(s, df) / sd
        out["zbar"] = (mean([p[value] for p in hires]) - mean([p[value] for p in pool])) / sd
    out.update(naive=r, link=undo(r, out["u"]), lo=undo(lo, out["u"]), hi=undo(hi, out["u"]),
               p=_two_sided(math.atanh(r) * math.sqrt(df - 2)) if abs(r) < 1 else 0.0)
    out["verdict"] = verdict(out["lo"], out["hi"])
    return out


def difference(a: dict, b: dict) -> dict | None:
    """Method a minus method b, with the interval built from the two (Zou 2007, for independent correlations)."""
    if a["link"] is None or b["link"] is None:
        return None
    d = a["link"] - b["link"]
    return {"link": d, "lo": d - math.sqrt((a["link"] - a["lo"]) ** 2 + (b["hi"] - b["link"]) ** 2),
            "hi": d + math.sqrt((a["hi"] - a["link"]) ** 2 + (b["link"] - b["lo"]) ** 2)}


def holm(ps: list) -> list:
    order = sorted(range(len(ps)), key=lambda i: (ps[i], i))
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


# ---- the criteria on the scorecard -------------------------------------------------------------------------------
def criteria(people: list, names: list) -> list:
    """Each criterion against the result, among everyone interviewed. Hiring on the whole score bends what the hires
    show: someone strong on one criterion could afford to be weak on another, so among hires a useful criterion can
    look useless, or worse. The correction for selection on a third variable (Thorndike's Case III) undoes that, and
    the test is on the corrected link, with its standard error from each hire's influence on it. Holm over all."""
    rows = []
    for name in names:
        have = [p for p in people if p.get("score") is not None and p["criteria"].get(name) is not None]
        hires = [p for p in have if p["hired"] and p.get("result") is not None]
        row = {"name": name, "scored": len(have), "hires": len(hires), "link": None, "lo": None, "hi": None, "p": None,
               "mean": mean([p["criteria"][name] for p in have]) if have else None, "p_adjusted": None,
               "verdict": "few"}
        rows.append(row)
        if len(hires) < MIN_HIRES:
            continue
        def dev(rows_: list, f: object) -> list:
            return spread([f(p) for p in rows_], [""] * len(rows_))[0]
        x, z = dev(hires, lambda p, n=name: p["criteria"][n]), dev(hires, lambda p: p["score"])
        y, n = dev(hires, lambda p: p["result"]), len(hires)
        def m(a: list, b: list, n: int = n) -> float:
            return sum(p * q for p, q in zip(a, b, strict=True)) / n
        xz, yz, zz, xy = m(x, z), m(y, z), m(z, z), m(x, y)
        if min(zz, m(x, x), m(y, y)) <= 1e-12:
            continue
        all_z = dev(have, lambda p: p["score"])
        pool = m(all_z, all_z, len(have)) if len(have) - n >= MIN_HIRES else zz
        k = max(0.0, pool / zz - 1) / zz                # how much wider the pool's scores spread, over the variance
        cov = xy + k * xz * yz
        size = math.sqrt((m(x, x) + k * xz * xz) * (m(y, y) + k * yz * yz))
        slope = -2 * k / zz - 1 / (zz * zz) if k > 0 else 0.0
        pull = [a * b - xy + k * (yz * (a * c - xz) + xz * (b * c - yz)) + slope * xz * yz * (c * c - zz)
                for a, b, c in zip(x, y, z, strict=True)]
        se = math.sqrt(sum(v * v for v in pull) / (n - 3) / n)
        row["link"] = cov / size
        if se > 0:
            row.update(lo=max(-1.0, (cov - Z95 * se) / size), hi=min(1.0, (cov + Z95 * se) / size),
                       p=_two_sided(cov / se))
    tested = [r for r in rows if r["p"] is not None]
    for r, p in zip(tested, holm([r["p"] for r in tested]), strict=True):
        r["p_adjusted"] = p
        r["verdict"] = "unsure" if p >= ALPHA else "yes" if r["link"] > 0 else "against"
    return rows


def agreement(cards: list) -> dict:
    """Two interviewers, one candidate: how alike are their scores? cards: [{candidate, score}]. The one-way intraclass
    correlation says how much of a single interviewer's score belongs to the candidate rather than to who was asking;
    `mean` says the same of the average the company actually uses."""
    seen = defaultdict(list)
    for c in cards:
        if c["score"] is not None:
            seen[c["candidate"]].append(c["score"])
    many = [v for v in seen.values() if len(v) > 1]
    out = {"candidates": len(many), "one": None, "mean": None, "apart": None, "k": None}
    if len(many) < MIN_TWICE:
        return out
    n, total = len(many), sum(len(v) for v in many)
    grand = sum(sum(v) for v in many) / total
    between = sum(len(v) * (mean(v) - grand) ** 2 for v in many) / (n - 1)
    inside = sum(sum((x - mean(v)) ** 2 for x in v) for v in many) / (total - n)
    k = (total - sum(len(v) ** 2 for v in many) / total) / (n - 1)
    if between + (k - 1) * inside <= 0:
        return out
    one = max(0.0, (between - inside) / (between + (k - 1) * inside))
    gaps = [abs(a - b) for v in many for i, a in enumerate(v) for b in v[i + 1:]]
    return {**out, "one": one, "mean": k * one / (1 + (k - 1) * one), "apart": mean(gaps), "k": k}


# ---- out of ten people hired -------------------------------------------------------------------------------------
def wilson(k: int, n: int) -> tuple[float, float]:
    p, z2 = k / n, Z95 * Z95
    centre = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = Z95 * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return centre - half, centre + half


def good_from(results: list) -> float | None:
    """The result from which a hire counts as good, unless the company sets its own: the one nearest to half of them."""
    values = sorted(set(results))
    if len(values) < 2:
        return None
    share = {v: sum(r >= v for r in results) / len(results) for v in values[1:]}
    return min(values[1:], key=lambda v: (abs(share[v] - 0.5), -v))


def thirds(people: list, good: float) -> list:
    """Hires by score, in up to three groups that never split a tie: how many of each turned out well."""
    hires = sorted((p for p in people if p["hired"] and p.get("result") is not None and p.get("score") is not None),
                   key=lambda p: p["score"])
    n = len(hires)
    if n < MIN_HIRES:
        return []
    a, b = hires[n // 3]["score"], hires[(2 * n) // 3]["score"]
    parts = [("low", [p for p in hires if p["score"] < a]), ("middle", [p for p in hires if a <= p["score"] < b]),
             ("high", [p for p in hires if p["score"] >= b])]
    parts = [(k, v) for k, v in parts if v]
    if len(parts) == 2:
        parts = [("low", parts[0][1]), ("high", parts[1][1])]
    out = []
    for k, v in parts:
        g = sum(p["result"] >= good for p in v)
        lo, hi = wilson(g, len(v))
        out.append({"part": k, "from": v[0]["score"], "to": v[-1]["score"], "hires": len(v), "good": g,
                    "share": g / len(v), "lo": lo, "hi": hi})
    return out if len(out) > 1 else []


# ---- alike for everyone ------------------------------------------------------------------------------------------
_LOG = [0.0]


def _log_factorial(n: int) -> float:
    while len(_LOG) <= n:
        _LOG.append(_LOG[-1] + math.log(len(_LOG)))
    return _LOG[n]


def fisher(k1: int, n1: int, k2: int, n2: int) -> float:
    """Fisher's exact test, two-sided: right at the small counts of one company's interviews."""
    k, n, f = k1 + k2, n1 + n2, _log_factorial
    base = f(k) + f(n - k) + f(n1) + f(n2) - f(n)
    def p(x: int) -> float:
        return math.exp(base - f(x) - f(k - x) - f(n1 - x) - f(n2 - k + x))
    seen = p(k1)
    return min(1.0, sum(q for x in range(max(0, k - n2), min(k, n1) + 1) if (q := p(x)) <= seen * (1 + 1e-7)))


def passing(people: list, columns: list) -> list:
    """Who gets through the interview, group by group, each against the group that passes most often."""
    out = []
    for col in columns:
        seen = defaultdict(list)
        for p in people:
            if p.get(col) not in (None, "") and p.get("passed") is not None:
                seen[str(p[col])].append(1 if p["passed"] else 0)
        big = {g: v for g, v in seen.items() if len(v) >= MIN_GROUP}
        if not big or len(seen) < 2:
            continue
        # a group this small is compared, but it is not the yardstick for the others
        sizeable = [g for g in big if len(big[g]) >= SMALL_SHARE * sum(map(len, seen.values()))] or list(big)
        top = min(sizeable, key=lambda g: (-mean(big[g]), g))
        for g in sorted(seen):
            v, few = seen[g], g not in big
            rate, best = mean(v), mean(big[top])
            out.append({"column": col, "group": g, "seen": len(v), "passed": sum(v), "rate": None if few else rate,
                        "top": g == top, "ratio": None if few or best == 0 else rate / best,
                        "p": None if few or g == top else fisher(sum(v), len(v), sum(big[top]), len(big[top]))})
    tested = [r for r in out if r["p"] is not None]
    for r, p in zip(tested, holm([r["p"] for r in tested]), strict=True):
        r["p_adjusted"] = p
    for r in out:
        r.setdefault("p_adjusted", None)
        low = r["ratio"] is not None and r["ratio"] < FOUR_FIFTHS
        sure = r["p_adjusted"] is not None and r["p_adjusted"] < ALPHA
        r["verdict"] = ("few" if r["rate"] is None else "top" if r["top"] else "gap" if low and sure
                        else "watch" if low else "small" if sure else "none")
    return out


def solve(a: list, b: list) -> tuple[list, list]:
    """Solution and inverse of a small symmetric system, by Gauss-Jordan with pivoting."""
    n = len(b)
    m = [list(map(float, row)) + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(m[i][c]))
        if abs(m[p][c]) < 1e-12:
            raise ZeroDivisionError
        m[c], m[p] = m[p], m[c]
        d = m[c][c]
        m[c] = [x / d for x in m[c]]
        for i in range(n):
            if i != c:
                f = m[i][c]
                m[i] = [x - f * y for x, y in zip(m[i], m[c], strict=True)]
    inv = [row[n:] for row in m]
    return [sum(x * y for x, y in zip(row, b, strict=True)) for row in inv], inv


def _regress(columns: list, y: list) -> tuple[list, list] | None:
    n, k = len(y), len(columns)
    xx = [[sum(p * q for p, q in zip(a, b, strict=True)) for b in columns] for a in columns]
    try:
        beta, inv = solve(xx, [sum(p * q for p, q in zip(a, y, strict=True)) for a in columns])
    except ZeroDivisionError:
        return None
    rss = sum((v - sum(b * c[i] for b, c in zip(beta, columns, strict=True))) ** 2 for i, v in enumerate(y))
    s2 = rss / (n - k)
    return beta, [math.sqrt(max(0.0, s2 * inv[i][i])) for i in range(k)]


def alike(people: list, columns: list) -> list:
    """Cleary's question: at the same score, does one group turn out better than the largest one (the interview
    underrates it) or worse, and does the score say as much about it? Scores are standardised within each method."""
    hires = [p for p in people if p["hired"] and p.get("result") is not None and p.get("score") is not None]
    by = defaultdict(list)
    for p in hires:
        by[p.get("method") or ""].append(p["score"])
    scale = {}
    for m, v in by.items():
        dev, df = spread(v, [""] * len(v))
        scale[m] = (mean(v), _sd(dev, df))
    hires = [(p, (p["score"] - scale[m][0]) / scale[m][1]) for p in hires if scale[m := p.get("method") or ""][1] > 0]
    out = []
    for col in columns:
        seen = defaultdict(list)
        for p, z in hires:
            if p.get(col) not in (None, ""):
                seen[str(p[col])].append((z, p["result"]))
        if len(seen) < 2:
            continue
        main = min(seen, key=lambda g: (-len(seen[g]), g))
        for g in sorted(seen):
            if g == main:
                continue
            row = {"column": col, "group": g, "against": main, "hires": len(seen[g]), "gap": None, "p_gap": None,
                   "slope": None, "p_slope": None}
            out.append(row)
            if min(len(seen[g]), len(seen[main])) < MIN_LINE:
                continue
            both = [(z, y, 1.0) for z, y in seen[g]] + [(z, y, 0.0) for z, y in seen[main]]
            z, y, d = [b[0] for b in both], [b[1] for b in both], [b[2] for b in both]
            one = [1.0] * len(both)
            flat, bent = _regress([one, z, d], y), _regress([one, z, d, [a * b for a, b in zip(z, d, strict=True)]], y)
            if flat and bent and flat[1][2] > 0 and bent[1][3] > 0:
                row.update(gap=flat[0][2], p_gap=_two_sided(flat[0][2] / flat[1][2]),
                           slope=bent[0][3], p_slope=_two_sided(bent[0][3] / bent[1][3]))
    tests = [(r, k) for r in out for k in ("p_gap", "p_slope") if r[k] is not None]
    adjusted = holm([r[k] for r, k in tests])
    sure = {(id(r), k) for (r, k), p in zip(tests, adjusted, strict=True) if p < ALPHA}
    for r in out:
        r["verdict"] = ("few" if r["p_gap"] is None else "under" if (id(r), "p_gap") in sure and r["gap"] > 0
                        else "over" if (id(r), "p_gap") in sure else "slope" if (id(r), "p_slope") in sure else "alike")
    return out


# ---- what it is worth, and how many hires it takes ---------------------------------------------------------------
def worth(v: dict, pay: float, low: float, high: float, hours: float, hourly: float, interviews: float) -> dict | None:
    """Value of choosing by this score rather than by lot among the people interviewed, per hire and year
    (Brogden-Cronbach-Gleser): link x mean standard score of the hires x the money value of one standard deviation of
    performance, taken as a share of pay between low and high. Cost: the interviewers' time. The range joins the lowest
    link with the lowest share and the highest with the highest."""
    if v["link"] is None or not v["zbar"] or v["zbar"] <= 0 or pay <= 0:
        return None
    def at(link: float, share: float) -> float:
        return link * v["zbar"] * share * pay
    middle, cost = (low + high) / 2, interviews * hours * hourly
    return {"value": at(v["link"], middle), "lo": at(v["lo"], low if v["lo"] > 0 else high), "hi": at(v["hi"], high),
            "cost": cost, "even": cost / (v["zbar"] * middle * pay), "even_low": cost / (v["zbar"] * high * pay),
            "even_high": cost / (v["zbar"] * low * pay)}


def needed(link: float, u: float | None) -> int:
    """Hires with a result before a real link of this size shows up four times out of five."""
    return math.ceil(((Z95 + Z80) / math.atanh(shrink(link, u))) ** 2 + 3)


def needed_two(a: float, b: float, u: float | None) -> int:
    """Hires for each of two ways of interviewing before the better one is told apart four times out of five."""
    return math.ceil(2 * ((Z95 + Z80) / (math.atanh(shrink(a, u)) - math.atanh(shrink(b, u)))) ** 2 + 3)


def stayed(start: object, left: object, until: object, days: int = 365) -> int | None:
    """1 if the person was still here a year after joining, 0 if they left sooner, None if a year has not passed yet.

    Whoever joined less than a year ago does not count even if they have already left: counting only the leavers among
    the recent hires would make it look as if more people leave."""
    if start is None or (left is not None and left < start) or (until - start).days < days:
        return None
    return 0 if left is not None and (left - start).days < days else 1
