import hashlib
import re

import pandas as pd

import build_brief
import config as C

DELIV = C.ROOT / "deliverables"


def test_pdf_was_rendered_from_the_current_brief():
    recorded = (DELIV / "brief.pdf.sha256").read_text().split()[0]
    assert recorded == hashlib.sha256((DELIV / "brief.html").read_bytes()).hexdigest(), (
        "deliverables/brief.html changed: run python tools/render_brief.py")


def test_pdf_is_one_page():
    pdf = (DELIV / "brief.pdf").read_bytes()
    assert len(re.findall(rb"/Type\s*/Page(?!s)", pdf)) == 1


def test_brief_is_rebuilt_byte_for_byte():
    before = (DELIV / "brief.html").read_text(encoding="utf-8")
    assert build_brief.build() == before


def test_brief_carries_the_report_figures():
    page = (DELIV / "brief.html").read_text(encoding="utf-8")
    cost = pd.read_csv(C.REPORTS / "channel_cost.csv", index_col=0)
    for v in cost["cost_per_hire_who_stayed"]:
        assert f"€{v:,.0f}" in page
    assert "0.52 times the rate" in page
    plan = pd.read_csv(C.REPORTS / "plan_fy2027.csv")
    assert f"{plan['applicants_needed'].sum():,.0f} applicants" in page
