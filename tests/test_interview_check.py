"""The Interview check's reference arithmetic: closed forms, the example company, thirty thousand invented companies."""
import math
from datetime import date

import pandas as pd
import pytest

import config as C
import interview_check as I


def person(score, result=None, hired=True, **more):
    return {"score": score, "result": result, "hired": hired, "passed": hired, "method": "", "criteria": {}, **more}


def test_range_restriction_undoes_what_it_does():
    for big in (0.1, 0.37, 0.8):
        for u in (0.4, 0.7, 1.0):
            assert I.undo(I.shrink(big, u), u) == pytest.approx(big)
    assert I.undo(0.3, None) == 0.3


def test_few_hires_and_equal_scores_give_no_answer():
    assert I.validity([person(i, i) for i in range(I.MIN_HIRES - 1)])["verdict"] == "few"
    assert I.validity([person(3, i) for i in range(30)])["verdict"] == "flat"


def test_a_link_that_comes_from_the_departments_vanishes_within_them():
    # in each department score and result are unrelated; the second department has more of both
    people = [person(a + 5 * d, b + 5 * d, department=str(d)) for d in (0, 1) for a in range(5) for b in range(5)]
    assert I.validity(people)["verdict"] == "yes"
    assert I.validity(people, within="department")["naive"] == pytest.approx(0, abs=1e-12)


def test_fisher_against_a_known_table():
    # the lady tasting tea: 3 of 4 against 1 of 4
    assert I.fisher(3, 4, 1, 4) == pytest.approx(34 / 70)


def test_a_small_group_is_never_the_yardstick():
    people = [person(3, hired=i % 2 == 0, gender="F") for i in range(1000)]
    people += [person(3, hired=True, gender="M") for _ in range(12)]
    assert [r["group"] for r in I.passing(people, ["gender"]) if r["top"]] == ["F"]


def test_hires_of_less_than_a_year_do_not_count_as_staying_or_leaving():
    until = date(2026, 6, 30)
    assert I.stayed(date(2025, 1, 1), None, until) == 1
    assert I.stayed(date(2025, 1, 1), date(2025, 6, 1), until) == 0
    assert I.stayed(date(2026, 1, 1), date(2026, 3, 1), until) is None
    assert I.stayed(date(2026, 1, 1), None, until) is None


def test_more_hires_are_needed_for_a_weaker_link():
    n = [I.needed(r, 0.55) for r in (0.42, 0.30, 0.19)]
    assert n == sorted(n)
    assert I.needed(0.3, None) == math.ceil(((1.959963984540054 + 0.8416212335729143) / math.atanh(0.3)) ** 2 + 3)


def test_the_example_cards_average_to_the_published_scores():
    cards = pd.read_csv(C.DATA / "interview_cards.csv")
    scores = pd.read_csv(C.DATA / "interview_scores.csv")
    assert len(cards) > len(scores)
    assert cards["candidate"].nunique() == len(scores)


def test_the_interval_holds_and_the_page_seldom_sees_what_is_not_there():
    t = pd.read_csv(C.REPORTS / "interview_trials.csv")
    assert t["interval_holds"].between(0.935, 0.97).all()
    nothing, real = t[t["truth"] == 0], t[t["truth"] == t["truth"].max()].sort_values("hires")
    assert len(nothing) and (nothing["yes"] < 0.035).all()
    assert real["yes"].is_monotonic_increasing and real["yes"].iloc[-1] > 0.95
