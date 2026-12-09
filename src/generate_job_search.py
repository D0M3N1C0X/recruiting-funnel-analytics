"""
A synthetic job search: six months of one person's applications, in the columns job-search-agent's `jsa export`
writes, so the job-search funnel page has an example to open and its tests have data with a known truth.

Nothing here describes a real person or employer. Two effects are planted, stated here and in data/README.md:

1. Referrals are answered more often (10% never answered, against 25%) and, once answered, invited to an interview
   far more often (half of them, against 12%).
2. One-click applications ("Easy Apply") are answered less often (55% never answered) and rarely lead to an
   interview (6% of those answered).

Everything else (country, track, where the posting came from) is drawn with no effect, so the page should find a
difference for referrals, perhaps for Easy Apply, and nothing for the rest.

Deterministic: Python's own random with a fixed seed, so the file is byte-identical on every platform.
"""
import csv
import random
from datetime import date, timedelta

import job_search as J

SEED = 2026
N = 200
SILENT = {"Easy Apply": 0.55, "Referral": 0.10}       # share never answered; 0.25 for every other channel
INTERVIEW = {"Referral": 0.50, "Easy Apply": 0.06}    # of those answered, share invited straight to interview; 0.12
START, DAYS = date(2026, 6, 1), 183
CHANNELS = [("Company site", 0.38), ("Easy Apply", 0.30), ("Referral", 0.12), ("Recruiter", 0.08),
            ("Job board", 0.12)]
SOURCES = ["greenhouse", "lever", "workable", "smartrecruiters", "personio", "recruitee"]
COUNTRIES = [("IT", 0.40), ("PL", 0.25), ("DE", 0.15), ("ES", 0.10), ("NL", 0.10)]
TRACKS = [("hr_advisory", 0.5), ("people_analytics", 0.3), ("hr_operations", 0.2)]
TITLES = {"hr_advisory": "HR Advisor", "people_analytics": "People Analytics Specialist",
          "hr_operations": "HR Operations Specialist"}
CITY = {"IT": "Milan", "PL": "Kraków", "DE": "Munich", "ES": "Barcelona", "NL": "Amsterdam"}
COLUMNS = ["company", "title", "location", "track", "status", "channel", "created_at", "submitted_at",
           "last_update", "url", "notes", "furthest_stage", "outcome", "first_reply_at", "source", "country"]


def _pick(rng: random.Random, options: list[tuple[str, float]]) -> str:
    return rng.choices([o for o, _ in options], weights=[w for _, w in options])[0]


def _stamp(d: date) -> str:
    return f"{d.isoformat()}T09:00:00+00:00"


def application(rng: random.Random, i: int) -> dict:
    channel, country, track = _pick(rng, CHANNELS), _pick(rng, COUNTRIES), _pick(rng, TRACKS)
    created = START + timedelta(days=rng.randrange(DAYS))
    row = {"company": f"Employer {i:03d}", "title": TITLES[track], "location": CITY[country], "track": track,
           "channel": channel, "created_at": _stamp(created), "submitted_at": "", "url": "", "notes": "",
           "first_reply_at": "", "source": rng.choice(SOURCES), "country": country}
    # About one in eight stays in preparation, and one in twenty is dropped before it is sent.
    u = rng.random()
    if u < 0.125:
        stage = rng.choice(["shortlisted", "drafted", "ready"])
        return {**row, "status": stage, "furthest_stage": stage, "outcome": "open", "last_update": _stamp(created)}
    if u < 0.175:
        stage = rng.choice(["shortlisted", "drafted"])
        return {**row, "status": "withdrawn", "furthest_stage": stage, "outcome": "withdrawn",
                "last_update": _stamp(created)}
    sent = created + timedelta(days=rng.randrange(0, 5))
    row["submitted_at"] = _stamp(sent)
    silent = SILENT.get(channel, 0.25)
    interview = INTERVIEW.get(channel, 0.12)
    reply = sent + timedelta(days=1 + int(rng.expovariate(1 / 9)))
    end = date(2026, 12, 1)
    if reply > end or rng.random() < silent:
        # No answer: still open if it is recent, otherwise marked ghosted after the follow-up horizon.
        recent = (end - sent).days < 35
        status = "submitted" if recent or rng.random() < 0.3 else "ghosted"
        return {**row, "status": status, "furthest_stage": "submitted",
                "outcome": "open" if status == "submitted" else "ghosted", "last_update": _stamp(sent)}
    row["first_reply_at"] = _stamp(reply)
    # The answer: a rejection, a screening call that may lead on to an interview, or straight to the interview.
    v = rng.random()
    if v < interview:
        stage = "interview"
    elif v < interview + 0.30:
        stage = "screening"
    else:
        return {**row, "status": "rejected", "furthest_stage": "submitted", "outcome": "rejected",
                "last_update": _stamp(reply)}
    if stage == "interview" and rng.random() < 0.25:
        stage = "offer"
    if stage == "offer":
        return {**row, "status": "offer", "furthest_stage": "offer", "outcome": "offer", "last_update": _stamp(reply)}
    w = rng.random()
    outcome = "withdrawn" if w < 0.08 else "open" if w < 0.30 else "rejected"
    return {**row, "status": stage if outcome == "open" else outcome, "furthest_stage": stage, "outcome": outcome,
            "last_update": _stamp(reply)}


def write() -> int:
    rng = random.Random(SEED)
    rows = sorted((application(rng, i + 1) for i in range(N)), key=lambda r: (r["created_at"], r["company"]))
    with J.SAMPLE.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return len(rows)


if __name__ == "__main__":
    print(f"{write()} applications -> {J.SAMPLE.relative_to(J.ROOT)}")
