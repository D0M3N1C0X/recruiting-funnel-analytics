"""
The analysis as a live Excel model: deliverables/recruiting_funnel.xlsx.

The Applications sheet is the ATS export itself, one row per application; the Hires sheet is the 859 hires joined to
the employee file. Every number on Funnel, Fairness and Channels is a formula on those two sheets and on Drivers, so
a recruiter can paste next year's export over the data and read the new answers - and the Reconciliation sheet checks
each formula against Python. Yellow cells are levers; blue cells are inputs; black cells are formulas.
"""
from datetime import date, datetime
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill

import config as C
import fairness
import funnel
import sources
from deterministic import normalise

OUTPUT = C.DELIVERABLES / "recruiting_funnel.xlsx"
FONT = "Arial"
BLUE, INK, MUTED, WHITE = "0000FF", "1B2430", "5F6B7A", "FFFFFF"
HEADER = PatternFill("solid", fgColor="1F3A5F")
YELLOW = PatternFill("solid", fgColor="FFF4C2")
GREEN_FILL, RED_FILL = PatternFill("solid", fgColor="D9F2E3"), PatternFill("solid", fgColor="F8D7DA")
NUM1, NUM2, PCT, EUR = "#,##0.0", "#,##0.00", "0.0%", "€#,##0"
APP_COLS = ["application", "requisition", "country", "department", "level", "source", "gender", "age_band",
            "career_break", "furthest_stage", "outcome"]
DIM_COL = {"gender": "G", "age_band": "H", "career_break": "I"}
LATER = {s: C.STAGES[i + 1:] for i, s in enumerate(C.STAGES)}


def put(ws, ref, value, *, color=INK, bold=False, italic=False, size=10, fmt=None, fill=None, wrap=False) -> None:
    c = ws[ref]
    c.value = value
    c.font = Font(name=FONT, color=color, bold=bold, italic=italic, size=size)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if wrap:
        c.alignment = Alignment(wrap_text=True, vertical="top")


def header(ws, row: int, labels: list[str], height: int = 32) -> None:
    for i, label in enumerate(labels, start=1):
        c = ws.cell(row=row, column=i, value=label)
        c.font = Font(name=FONT, color=WHITE, bold=True)
        c.fill = HEADER
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = height


def title(ws, text: str, sub: str) -> None:
    put(ws, "A1", text, bold=True, size=14)
    put(ws, "A2", sub, color=MUTED, italic=True)


def widths(ws, spec: dict) -> None:
    for k, v in spec.items():
        ws.column_dimensions[k].width = v


def q(s: str) -> str:
    return '"' + s.replace('"', '""') + '"'


class Model:
    def __init__(self, apps: pd.DataFrame, reqs: pd.DataFrame):
        self.apps, self.reqs = apps, reqs
        self.wb = Workbook()
        self.checks: list[tuple] = []
        self.n = len(apps)
        self.D: dict[str, str] = {}

    def check(self, area: str, item: str, value: float, ref: str) -> None:
        self.checks.append((area, item, float(value), ref))

    def a(self, col: str) -> str:
        """An Applications column, bounded to the data."""
        return f"Applications!${col}$2:${col}${self.n + 1}"

    def h(self, col: str) -> str:
        return f"Hires!${col}$6:${col}${5 + self.nh}"

    # ---- Drivers --------------------------------------------------------------------------------------------------
    def drivers(self, ws) -> None:
        title(ws, "Drivers", "Yellow: levers. Blue: inputs from the rest of the portfolio.")
        widths(ws, {"A": 52, "B": 16, "C": 4, "D": 22, "E": 16})
        D = self.D
        rows = [("fy_end", "End of the year (leavers counted up to this date)", C.FY_END, "yyyy-mm-dd", BLUE, None),
                ("four_fifths", "Four-fifths threshold", C.FOUR_FIFTHS, PCT, INK, YELLOW),
                ("alpha", "Significance level, after Holm's adjustment", fairness.ALPHA, PCT, INK, YELLOW),
                ("z95", "z for a 95% interval", 1.96, NUM2, INK, None),
                ("agency_fee", "Agency fee, share of the hire's base pay (illustrative)", C.AGENCY_FEE, PCT, INK, YELLOW),
                ("referral", "Referral bonus, € (illustrative)", C.REFERRAL_BONUS, EUR, INK, YELLOW)]
        for k, v in C.AD_COST.items():
            rows.append((f"ad_{k}", f"Advert per requisition, {k}, € (illustrative)", v, EUR, INK, YELLOW))
        r = 4
        for key, label, value, fmt, color, fill in rows:
            put(ws, f"A{r}", label)
            put(ws, f"B{r}", value, color=color, fmt=fmt, fill=fill)
            D[key] = f"Drivers!$B${r}"
            r += 1
        put(ws, f"A{r}", "Requisitions (one hire each)")
        put(ws, f"B{r}", f'=COUNTIF({self.a("K")},"Hired")', fmt="#,##0")
        D["reqs"] = f"Drivers!$B${r}"
        self.check("Drivers", "Requisitions", len(self.reqs), D["reqs"])
        put(ws, "D3", "Cost per hire by country", bold=True)
        put(ws, "D4", "workforce-cost-model, COST_PER_HIRE", color=MUTED, italic=True)
        cph = sources.wcm_cost_per_hire()
        for i, c in enumerate(C.COUNTRIES, start=5):
            put(ws, f"D{i}", c)
            put(ws, f"E{i}", cph[c], color=BLUE, fmt=EUR)
        D["cph_keys"] = f"Drivers!$D$5:$D${4 + len(C.COUNTRIES)}"
        D["cph_vals"] = f"Drivers!$E$5:$E${4 + len(C.COUNTRIES)}"
        put(ws, "D11", "FY2027 hires by department", bold=True)
        put(ws, "D12", "strategic-workforce-plan, base case", color=MUTED, italic=True)
        plan = funnel.plan_hires()
        for i, d in enumerate(C.DEPARTMENTS, start=13):
            put(ws, f"D{i}", d)
            put(ws, f"E{i}", float(plan[d]), color=BLUE, fmt=NUM2)
            D[f"plan_{d}"] = f"Drivers!$E${i}"

    # ---- Data -----------------------------------------------------------------------------------------------------
    def applications(self, ws) -> None:
        header(ws, 1, APP_COLS, height=20)
        for row in self.apps[APP_COLS].itertuples(index=False):
            ws.append([int(v) if k == "career_break" else v for k, v in zip(APP_COLS, row, strict=True)])
        ws.freeze_panes = "A2"
        widths(ws, {"A": 12, "B": 10, "C": 8, "D": 18, "E": 6, "F": 13, "G": 7, "H": 10, "I": 8, "J": 13, "K": 15})

    def hires(self, ws) -> None:
        h = sources.hires(self.apps)
        self.nh = len(h)
        title(ws, "Hires", "The FY2026 hires, joined to the employee file. Blue: data. Black: whether they left by "
              "the end of the year, their time in post, and what their hire cost.")
        header(ws, 5, ["Employee", "Channel", "Country", "Hire date", "Exit date", "Base pay, €", "Left by year end",
                       "Years in post", "Base cost", "Channel cost", "Cost"])
        widths(ws, {"A": 11, "B": 13, "C": 8, "D": 12, "E": 12, "F": 12, "G": 10, "H": 10, "I": 11, "J": 12, "K": 11})
        D = self.D
        for r, x in enumerate(h.itertuples(), start=6):
            put(ws, f"A{r}", x.employee_id, color=BLUE)
            put(ws, f"B{r}", x.source, color=BLUE)
            put(ws, f"C{r}", x.country, color=BLUE)
            put(ws, f"D{r}", date.fromisoformat(x.hire_date), color=BLUE, fmt="yyyy-mm-dd")
            if isinstance(x.exit_date, str) and x.exit_date:
                put(ws, f"E{r}", date.fromisoformat(x.exit_date), color=BLUE, fmt="yyyy-mm-dd")
            put(ws, f"F{r}", float(x.base_salary_eur), color=BLUE, fmt=EUR)
            put(ws, f"G{r}", f'=IF(AND(E{r}<>"",E{r}<={D["fy_end"]}),1,0)')
            put(ws, f"H{r}", f'=(IF(G{r}=1,E{r},{D["fy_end"]})-D{r})/365.25', fmt="0.000")
            put(ws, f"I{r}", f'=INDEX({D["cph_vals"]},MATCH(C{r},{D["cph_keys"]},0))', fmt=EUR)
            ads = "".join(f'IF(B{r}={q(k)},{D[f"ad_{k}"]}*{D["reqs"]}/COUNTIF($B$6:$B${5 + self.nh},{q(k)}),'
                          for k in C.AD_COST)
            put(ws, f"J{r}", f'=IF(B{r}="Agency",{D["agency_fee"]}*F{r},IF(B{r}="Referral",{D["referral"]},'
                f'{ads}0{")" * len(C.AD_COST)}))', fmt=EUR)
            put(ws, f"K{r}", f"=I{r}+J{r}", fmt=EUR)
        ws.freeze_panes = "A6"

    # ---- Funnel ---------------------------------------------------------------------------------------------------
    def funnel(self, ws) -> None:
        title(ws, "Funnel", "Stage by stage, applicants per hire, and what the FY2027 plan needs.")
        header(ws, 4, ["Stage", "Stopped here", "Reached", "Went on", "Rejected", "Withdrew", "Pass rate"])
        widths(ws, {"A": 18, "B": 14, "C": 12, "D": 12, "E": 12, "F": 12, "G": 12})
        st = funnel.stages(self.apps).set_index("stage")
        first, last = 5, 4 + len(C.STAGES)
        J, K = self.a("J"), self.a("K")
        for r, s in enumerate(C.STAGES, start=first):
            put(ws, f"A{r}", s)
            put(ws, f"B{r}", f"=COUNTIF({J},{q(s)})", fmt="#,##0")
            put(ws, f"C{r}", f"=SUM(B{r}:B${last})", fmt="#,##0")
            if s == "Hired":
                continue
            put(ws, f"D{r}", f"=C{r + 1}", fmt="#,##0")
            put(ws, f"E{r}", f'=COUNTIFS({J},{q(s)},{K},"Rejected")+COUNTIFS({J},{q(s)},{K},"Not selected")', fmt="#,##0")
            put(ws, f"F{r}", f'=COUNTIFS({J},{q(s)},{K},"Withdrew")+COUNTIFS({J},{q(s)},{K},"Declined offer")', fmt="#,##0")
            put(ws, f"G{r}", f"=D{r}/C{r}", fmt=PCT)
            for col, f in (("C", "reached"), ("E", "rejected"), ("F", "withdrew"), ("G", "pass_rate")):
                self.check("Funnel", f"{s}: {f}", st.loc[s, f], f"Funnel!{col}{r}")
        r0 = last + 3
        put(ws, f"A{r0 - 1}", "Applicants per hire, by level", bold=True)
        header(ws, r0, ["Level", "Applicants", "Hires", "Per hire"], height=20)
        lv = funnel.yields(self.apps, "level")
        for r, lvl in enumerate(C.LEVELS, start=r0 + 1):
            put(ws, f"A{r}", lvl)
            put(ws, f"B{r}", f"=COUNTIF({self.a('E')},{q(lvl)})", fmt="#,##0")
            put(ws, f"C{r}", f'=COUNTIFS({self.a("E")},{q(lvl)},{K},"Hired")', fmt="#,##0")
            put(ws, f"D{r}", f"=B{r}/C{r}", fmt=NUM1)
            self.check("Funnel", f"{lvl}: applicants per hire", lv.loc[lvl, "per_hire"], f"Funnel!D{r}")
        r0 += len(C.LEVELS) + 3
        put(ws, f"A{r0 - 1}", "What the FY2027 plan needs", bold=True)
        header(ws, r0, ["Department", "Applicants", "Hires", "Per hire", "FY2027 hires", "Applicants needed"], height=32)
        plan = funnel.plan_needs(self.apps)
        for r, d in enumerate(C.DEPARTMENTS, start=r0 + 1):
            put(ws, f"A{r}", d)
            put(ws, f"B{r}", f"=COUNTIF({self.a('D')},{q(d)})", fmt="#,##0")
            put(ws, f"C{r}", f'=COUNTIFS({self.a("D")},{q(d)},{K},"Hired")', fmt="#,##0")
            put(ws, f"D{r}", f"=B{r}/C{r}", fmt=NUM1)
            put(ws, f"E{r}", f"={self.D[f'plan_{d}']}", fmt=NUM1)
            put(ws, f"F{r}", f"=ROUND(E{r}*D{r},0)", fmt="#,##0")
            self.check("Funnel", f"{d}: applicants needed", plan.loc[d, "applicants_needed"], f"Funnel!F{r}")
        r = r0 + len(C.DEPARTMENTS) + 1
        put(ws, f"A{r}", "Total", bold=True)
        put(ws, f"F{r}", f"=SUM(F{r0 + 1}:F{r - 1})", bold=True, fmt="#,##0")
        self.check("Funnel", "Applicants needed, total", plan["applicants_needed"].sum(), f"Funnel!F{r}")

    # ---- Fairness -------------------------------------------------------------------------------------------------
    def fairness(self, ws) -> None:
        title(ws, "Fairness", "Selection rate = moved on / (moved on + rejected); withdrawals left out. Each group is "
              "compared with the highest at its stage: impact ratio, two-proportion test, Holm's adjustment.")
        header(ws, 4, ["Stage", "Dimension", "Group", "Moved on", "Rejected", "Decided", "Rate", "Impact ratio",
                       "p", "Holm step", "p adjusted", "Below four-fifths", "Beyond chance", "Gap"])
        widths(ws, {"A": 14, "B": 13, "C": 16, "D": 10, "E": 10, "F": 10, "G": 9, "H": 10, "I": 10, "J": 10,
                    "K": 10, "L": 10, "M": 10, "N": 7})
        t = fairness.screen(self.apps)
        J, K = self.a("J"), self.a("K")
        r = 5
        self.rate_cell: dict[tuple, str] = {}
        blocks = []
        for s in fairness.DECIDED_AT:
            for dim, groups in fairness.DIMENSIONS.items():
                start = r
                col = self.a(DIM_COL[dim])
                for g in groups:
                    crit = g if isinstance(g, int) else q(g)
                    put(ws, f"A{r}", s)
                    put(ws, f"B{r}", dim)
                    put(ws, f"C{r}", fairness.LABELS[g])
                    put(ws, f"D{r}", "=" + "+".join(f"COUNTIFS({col},{crit},{J},{q(x)})" for x in LATER[s]), fmt="#,##0")
                    put(ws, f"E{r}", f'=COUNTIFS({col},{crit},{J},{q(s)},{K},"Rejected")'
                        f'+COUNTIFS({col},{crit},{J},{q(s)},{K},"Not selected")', fmt="#,##0")
                    put(ws, f"F{r}", f"=D{r}+E{r}", fmt="#,##0")
                    put(ws, f"G{r}", f"=D{r}/F{r}", fmt=PCT)
                    self.rate_cell[(s, dim, g)] = f"Fairness!$G${r}"
                    r += 1
                blocks.append((start, r - 1))
        self.fair_last = r - 1
        P, KH = f"$I$5:$I${r - 1}", f"$J$5:$J${r - 1}"
        for start, end in blocks:
            G = f"$G${start}:$G${end}"
            for i in range(start, end + 1):
                top = f"INDEX($F${start}:$F${end},MATCH(MAX({G}),{G},0))"
                topk = f"INDEX($D${start}:$D${end},MATCH(MAX({G}),{G},0))"
                put(ws, f"H{i}", f"=G{i}/MAX({G})", fmt="0.000")
                pool = f"((D{i}+{topk})/(F{i}+{top}))"
                put(ws, f"I{i}", f'=IF(G{i}=MAX({G}),"",2*(1-_xlfn.NORM.S.DIST(ABS(G{i}-MAX({G}))/SQRT({pool}*(1-{pool})'
                    f'*(1/F{i}+1/{top})),TRUE)))', fmt="0.0000")
                put(ws, f"J{i}", f'=IF(I{i}="","",MIN(1,(COUNT({P})-RANK(I{i},{P},1)+1)*I{i}))', fmt="0.0000")
                put(ws, f"K{i}", f'=IF(I{i}="","",_xlfn.MAXIFS({KH},{P},"<="&I{i}))', fmt="0.0000")
                put(ws, f"L{i}", f'=IF(H{i}<{self.D["four_fifths"]},1,0)')
                put(ws, f"M{i}", f'=IF(K{i}="",0,IF(K{i}<{self.D["alpha"]},1,0))')
                put(ws, f"N{i}", f"=L{i}*M{i}")
        for i, row in enumerate(t.itertuples(), start=5):
            self.check("Fairness", f"{row.stage}, {row.group}: rate", row.rate, f"Fairness!G{i}")
            self.check("Fairness", f"{row.stage}, {row.group}: impact ratio", row.impact_ratio, f"Fairness!H{i}")
            if pd.notna(row.p):
                self.check("Fairness", f"{row.stage}, {row.group}: p adjusted", row.p_adjusted, f"Fairness!K{i}")
        for col, rule in (("L", GREEN_FILL), ("N", RED_FILL)):
            ws.conditional_formatting.add(f"{col}5:{col}{r - 1}", CellIsRule(operator="equal", formula=["1"], fill=rule))
        r += 1
        put(ws, f"A{r}", "Gaps: below four-fifths and beyond chance", bold=True)
        put(ws, f"F{r}", f"=SUM(N5:N{r - 2})", bold=True)
        self.check("Fairness", "Number of gaps", int(t["verdict"].str.startswith("Gap").sum()), f"Fairness!F{r}")
        gaps = t[t["verdict"].str.startswith("Gap")]
        if len(gaps):
            back = {v: k for k, v in fairness.LABELS.items()}
            g0 = gaps.iloc[0]
            dim, grp, ref = g0["dimension"], back[g0["group"]], back[g0["reference"]]
            w = fairness.where_it_opens(self.apps, dim, grp, ref)
            r += 2
            put(ws, f"A{r}", f"Where it opens: {g0['group']} against {g0['reference']}", bold=True)
            header(ws, r + 1, ["Stage", "Ratio", "Cumulative"], height=20)
            for k, s in enumerate(fairness.DECIDED_AT):
                i = r + 2 + k
                put(ws, f"A{i}", s)
                put(ws, f"B{i}", f"={self.rate_cell[(s, dim, grp)]}/{self.rate_cell[(s, dim, ref)]}", fmt="0.000")
                put(ws, f"C{i}", f"=B{i}" if k == 0 else f"=C{i - 1}*B{i}", fmt="0.000")
                self.check("Fairness", f"Where it opens, {s}: cumulative", w["cumulative"].iloc[k], f"Fairness!C{i}")
        ws.freeze_panes = "D5"

    # ---- Channels -------------------------------------------------------------------------------------------------
    def channels(self, ws) -> None:
        title(ws, "Channels", "Yield, who stays, and cost per hire. Leaving is per person-year: a hire in May has had "
              "less time to leave than one in July.")
        header(ws, 4, ["Channel", "Applicants", "Hires", "Per hire", "CV: moved on", "CV: rejected", "CV pass rate",
                       "Left", "Person-years", "Leavers per person-year", "Others' rate", "Ratio", "95% low",
                       "95% high"])
        widths(ws, {"A": 14, **{c: 11 for c in "BCDEFGHIJKLMN"}})
        qt = sources.quality(self.apps).set_index("source")
        J, K, F = self.a("J"), self.a("K"), self.a("F")
        first, last = 5, 4 + len(C.SOURCES)
        HB, HG, HH = self.h("B"), self.h("G"), self.h("H")
        for r, s in enumerate(C.SOURCES, start=first):
            put(ws, f"A{r}", s)
            put(ws, f"B{r}", f"=COUNTIF({F},{q(s)})", fmt="#,##0")
            put(ws, f"C{r}", f"=COUNTIF({HB},{q(s)})", fmt="#,##0")
            put(ws, f"D{r}", f"=B{r}/C{r}", fmt=NUM1)
            put(ws, f"E{r}", "=" + "+".join(f"COUNTIFS({F},{q(s)},{J},{q(x)})" for x in LATER["CV screen"]), fmt="#,##0")
            put(ws, f"F{r}", f'=COUNTIFS({F},{q(s)},{J},"CV screen",{K},"Rejected")', fmt="#,##0")
            put(ws, f"G{r}", f"=E{r}/(E{r}+F{r})", fmt=PCT)
            put(ws, f"H{r}", f"=SUMIF({HB},{q(s)},{HG})", fmt="#,##0")
            put(ws, f"I{r}", f"=SUMIF({HB},{q(s)},{HH})", fmt=NUM1)
            put(ws, f"J{r}", f"=H{r}/I{r}", fmt="0.000")
            put(ws, f"K{r}", f"=(SUM($H${first}:$H${last})-H{r})/(SUM($I${first}:$I${last})-I{r})", fmt="0.000")
            put(ws, f"L{r}", f"=J{r}/K{r}", fmt="0.000")
            se = f"SQRT(1/H{r}+1/(SUM($H${first}:$H${last})-H{r}))"
            put(ws, f"M{r}", f"=L{r}*EXP(-{self.D['z95']}*{se})", fmt="0.000")
            put(ws, f"N{r}", f"=L{r}*EXP({self.D['z95']}*{se})", fmt="0.000")
            for col, f in (("D", "applicants_per_hire"), ("G", "cv_pass_rate"), ("J", "leave_rate"),
                           ("L", "rate_ratio"), ("M", "ratio_low"), ("N", "ratio_high")):
                self.check("Channels", f"{s}: {f}", qt.loc[s, f], f"Channels!{col}{r}")
        r0 = last + 3
        put(ws, f"A{r0 - 1}", "Cost per hire", bold=True)
        header(ws, r0, ["Channel", "Hires", "Base (cost model)", "Channel cost", "Cost per hire", "Total",
                        "Stayed to year end", "Per hire who stayed"])
        cost = sources.costs(self.apps, self.reqs)
        HI, HJ, HK = self.h("I"), self.h("J"), self.h("K")
        for k, s in enumerate(C.SOURCES):
            r, src = r0 + 1 + k, first + k
            put(ws, f"A{r}", s)
            put(ws, f"B{r}", f"=C{src}", fmt="#,##0")
            put(ws, f"C{r}", f"=AVERAGEIF({HB},{q(s)},{HI})", fmt=EUR)
            put(ws, f"D{r}", f"=AVERAGEIF({HB},{q(s)},{HJ})", fmt=EUR)
            put(ws, f"E{r}", f"=AVERAGEIF({HB},{q(s)},{HK})", fmt=EUR)
            put(ws, f"F{r}", f"=SUMIF({HB},{q(s)},{HK})", fmt=EUR)
            put(ws, f"G{r}", f"=1-H{src}/C{src}", fmt=PCT)
            put(ws, f"H{r}", f"=E{r}/G{r}", fmt=EUR)
            for col, f in (("E", "cost_per_hire"), ("F", "total"), ("H", "cost_per_hire_who_stayed")):
                self.check("Channels", f"{s}: {f}", cost.loc[s, f], f"Channels!{col}{r}")
        r = r0 + len(C.SOURCES) + 1
        put(ws, f"A{r}", "Total", bold=True)
        put(ws, f"F{r}", f"=SUM(F{r0 + 1}:F{r - 1})", bold=True, fmt=EUR)
        self.check("Channels", "Recruiting cost, total", cost["total"].sum(), f"Channels!F{r}")

    # ---- Reconciliation and read me -------------------------------------------------------------------------------
    def reconciliation(self, ws) -> None:
        title(ws, "Reconciliation", "Every formula result above, against the Python pipeline.")
        widths(ws, {"A": 12, "B": 44, "C": 3, "D": 18, "E": 18, "F": 14, "G": 8})
        header(ws, 6, ["Sheet", "Item", "", "Python", "Workbook", "Difference", "Match"])
        first, last = 7, 6 + len(self.checks)
        put(ws, "B3", (f'=IF(COUNTIF(G{first}:G{last},"No")=0,"All "&COUNTA(B{first}:B{last})&" checks match",'
                       f'COUNTIF(G{first}:G{last},"No")&" of "&COUNTA(B{first}:B{last})&" checks do not match")'),
            bold=True, size=12)
        for r, (area, item, value, ref) in enumerate(self.checks, start=first):
            put(ws, f"A{r}", area)
            put(ws, f"B{r}", item)
            put(ws, f"D{r}", value, color=BLUE, fmt="0.000000")
            put(ws, f"E{r}", f"={ref}", fmt="0.000000")
            put(ws, f"F{r}", f"=E{r}-D{r}", fmt="0.0E+00")
            put(ws, f"G{r}", f'=IF(ABS(E{r}-D{r})<=1E-9*MAX(1,ABS(D{r})),"Yes","No")')
        for text, fill in (("Yes", GREEN_FILL), ("No", RED_FILL)):
            ws.conditional_formatting.add(f"G{first}:G{last}", CellIsRule(operator="equal", formula=[f'"{text}"'],
                                                                           fill=fill))
        ws.freeze_panes = "A7"

    def readme(self, ws, names: list[str]) -> None:
        widths(ws, {"A": 3, "B": 22, "C": 100})
        put(ws, "B2", "Recruiting funnel, FY2026", bold=True, size=18)
        put(ws, "B3", "The portfolio's employer in Milan, Kraków, Munich and Barcelona: one year of its applicant "
            "tracking system. Synthetic data; not legal advice.", color=MUTED, size=12)
        text = {"Funnel": "Stage by stage, applicants per hire by level, and the applicants the FY2027 plan needs.",
                "Fairness": "Selection rates by stage for gender, age band and career break: four-fifths rule, "
                            "two-proportion test, Holm's adjustment, and where the gap opens.",
                "Channels": "Yield, leavers per person-year and cost per hire by channel.",
                "Drivers": "The levers (yellow) and the inputs from the cost model and the workforce plan (blue).",
                "Applications": "The ATS export, one row per application. Paste a new export with the same columns.",
                "Hires": "The hires joined to the employee file, with what each hire cost.",
                "Reconciliation": "Every result checked against the Python pipeline."}
        put(ws, "B5", "Sheets", bold=True, size=11)
        for i, n in enumerate(names[1:], start=6):
            put(ws, f"B{i}", n)
            put(ws, f"C{i}", text[n])
        r = 7 + len(names)
        put(ws, f"B{r}", "A new export", bold=True, size=11)
        put(ws, f"C{r}", f"The formulas read rows 2 to {self.n + 1} of Applications. A longer export needs the ranges "
            "extended; the Python pipeline and the browser tool take any length.", wrap=True)
        ws.row_dimensions[r].height = 32

    def build(self, path: Path) -> None:
        names = ["Read me", "Funnel", "Fairness", "Channels", "Drivers", "Applications", "Hires", "Reconciliation"]
        self.wb.active.title = names[0]
        for n in names[1:]:
            self.wb.create_sheet(n)
        self.applications(self.wb["Applications"])
        self.drivers(self.wb["Drivers"])
        self.hires(self.wb["Hires"])
        self.funnel(self.wb["Funnel"])
        self.fairness(self.wb["Fairness"])
        self.channels(self.wb["Channels"])
        self.reconciliation(self.wb["Reconciliation"])
        self.readme(self.wb["Read me"], names)
        for ws in self.wb.worksheets:
            ws.sheet_view.showGridLines = ws.title == "Applications"
        self.wb.calculation.fullCalcOnLoad = True
        self.wb.properties.creator = "Domenico Perroni"
        self.wb.properties.title = "Recruiting funnel"
        self.wb.properties.created = self.wb.properties.modified = datetime(2026, 1, 1)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.wb.save(path)
        normalise(path)


def build(apps: pd.DataFrame, reqs: pd.DataFrame, path: Path = OUTPUT) -> Model:
    m = Model(apps, reqs)
    m.build(path)
    return m


if __name__ == "__main__":
    a, r = funnel.load()
    m = build(a, r)
    print(f"workbook: {len(m.checks)} checks -> {OUTPUT.relative_to(C.ROOT)}")
