from datetime import date

import job_search as J


def row(**kw):
    x = J.canonical_row(kw)
    assert "row" in x, x
    return x["row"]


def test_jsa_export_columns_are_matched_by_name():
    headers = ["company", "title", "location", "track", "status", "channel", "created_at", "submitted_at",
               "last_update", "url", "notes", "furthest_stage", "outcome", "first_reply_at", "source", "country"]
    m = J.match_columns(headers)
    assert m["furthest_stage"] == "furthest_stage"      # the field's own name wins over the "status" alias
    assert m["outcome"] == "outcome"
    assert set(m) == {f for f, _, _ in J.FIELDS}


def test_a_single_status_column_is_enough():
    assert J.match_columns(["Company", "Status"]) == {"furthest_stage": "Status"}
    r = row(furthest_stage="Rejected")
    assert (r["stage"], r["outcome"], r["assumed"]) == ("submitted", "rejected", True)
    r = row(furthest_stage="Interview")
    assert (r["stage"], r["outcome"], r["assumed"]) == ("interview", "open", False)
    assert row(furthest_stage="offer")["outcome"] == "offer"


def test_aliases_in_italian_and_english():
    assert row(furthest_stage="Colloquio", outcome="Scartata")["stage"] == "interview"
    assert row(furthest_stage="applied", outcome="no reply")["outcome"] == "ghosted"
    assert row(furthest_stage="screening", outcome="")["outcome"] == "open"


def test_an_offer_outcome_means_the_offer_stage():
    assert row(furthest_stage="interview", outcome="offer")["stage"] == "offer"


def test_unknown_values_are_errors_not_guesses():
    assert J.canonical_row({"furthest_stage": "maybe"}) == {"error": {"field": "furthest_stage", "value": "maybe"}}
    assert J.canonical_row({"furthest_stage": "interview", "outcome": "?"})["error"]["field"] == "outcome"
    assert J.canonical_row({"furthest_stage": "", "outcome": "open"})["error"]["field"] == "furthest_stage"


def test_dates_keep_only_the_day_and_refuse_impossible_ones():
    r = row(furthest_stage="screening", submitted_at="2026-06-01T09:00:00+00:00", first_reply_at="2026-06-31")
    assert r["submitted_at"] == date(2026, 6, 1) and r["first_reply_at"] is None
    r = row(furthest_stage="screening", submitted_at="04/06/2026", first_reply_at="31.6.2026")
    assert r["submitted_at"] == date(2026, 6, 4) and r["first_reply_at"] is None  # as Excel saves it in Europe


def test_the_funnel_counts_only_settled_applications_in_the_rate():
    rows = [row(furthest_stage="submitted", outcome="open"), row(furthest_stage="submitted", outcome="rejected"),
            row(furthest_stage="screening", outcome="rejected"), row(furthest_stage="interview", outcome="open"),
            row(furthest_stage="drafted", outcome="open")]
    a = J.analyse(rows)
    first = a["stages"][0]
    assert (first["reached"], first["went_on"], first["open"]) == (4, 2, 1)
    assert first["pass_rate"] == 2 / 3
    assert a["preparing"] == 1 and a["summary"]["sent"] == 4
    assert a["summary"]["heard_back"] == 3 and a["summary"]["settled"] == 3


def test_fisher_matches_known_values():
    # R: fisher.test(matrix(c(3, 1, 1, 3), 2))$p.value = 0.4857143
    assert abs(J.fisher(3, 4, 1, 4) - 0.4857142857) < 1e-9
    assert abs(J.fisher(0, 10, 0, 10) - 1.0) < 1e-12


def test_small_groups_are_too_few_to_tell():
    rows = [row(furthest_stage="interview", outcome="open", channel="Referral") for _ in range(5)]
    rows += [row(furthest_stage="submitted", outcome="rejected", channel="Company site") for _ in range(30)]
    g = {x["key"]: x for x in J.analyse(rows)["groups"]["channel"]}
    assert g["Referral"]["reading"] == "too_few" and g["Referral"]["p"] is None


def test_the_sample_finds_what_was_planted_and_nothing_else():
    _, rows = J.read()
    readings = {(d, g["key"]): g["reading"] for d, gs in J.analyse(rows)["groups"].items() for g in gs}
    assert readings[("channel", "Referral")] == "higher"
    assert readings[("channel", "Easy Apply")] == "lower"
    flagged = {k for k, v in readings.items() if v in ("higher", "lower")}
    assert flagged == {("channel", "Referral"), ("channel", "Easy Apply")}
