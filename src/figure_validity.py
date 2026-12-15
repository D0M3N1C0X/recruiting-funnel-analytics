"""
reports/figures/validity_redraws.svg: what 200 runs of the same interview pilot read, naive and corrected, against
the planted validity. Colours come from the report page's own variables when the SVG is inlined there (so it follows
dark mode), with the light palette as fallback when GitHub shows the file on its own.
"""
import numpy as np
import pandas as pd

import config as C

FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
W, H = 920, 470
X0, X1 = 230, 880
LO, HI = -0.1, 0.7


def _x(v: float) -> float:
    return X0 + (v - LO) / (HI - LO) * (X1 - X0)


def _text(x: float, y: float, s: str, size: int = 12, colour: str = "muted", anchor: str = "start",
          weight: str = "normal") -> str:
    fallback = {"ink": "#1d1d1f", "muted": "#6e6e73", "accent": "#0066cc", "flag": "#d70015"}[colour]
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" style="fill:var(--{colour},{fallback})">{s}</text>')


def build(rd: pd.DataFrame, val: pd.DataFrame) -> str:
    rng = np.random.default_rng(11)
    v = val.set_index("format")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           'aria-label="Interview validity in 200 simulated pilots: naive and corrected estimates against the truth">',
           f'<rect width="{W}" height="{H}" style="fill:var(--plate,#ffffff)"/>',
           _text(50, 38, "How valid is the interview? The same pilot, run 200 times", 19, "ink", weight="600"),
           _text(50, 60, "Correlation of interview score with first-year performance rating.", 13),
           _text(50, 79, "Grey: hires only, as most analyses read it. Blue: corrected for range restriction. "
                         "Dashed: the planted truth. Diamond: this year's pilot.", 13)]
    for t in np.arange(0.0, 0.61, 0.1):
        out.append(f'<line x1="{_x(t):.1f}" y1="104" x2="{_x(t):.1f}" y2="{H - 50}" '
                   'style="stroke:var(--line,#e8e8ed)" stroke-width="1"/>')
        out.append(_text(_x(t), H - 30, f"{t:.1f}", anchor="middle"))
    out.append(_text((X0 + X1) / 2, H - 10, "correlation with performance", anchor="middle"))
    rows = [("Structured", 118), ("Unstructured", 284)]
    for fmt, top in rows:
        truth = C.PLANTED_VALIDITY[fmt]
        out.append(_text(50, top + 18, f"{fmt} interview", 14, "ink", weight="600"))
        for k, (col, label, colour) in enumerate((("naive", "Hires only", "muted"),
                                                  ("corrected", "Corrected", "accent"))):
            yc = top + 50 + k * 60
            out.append(_text(50, yc + 4, label, 13, colour))
            xs = rd.loc[rd["format"] == fmt, col].to_numpy()
            jit = rng.uniform(-14, 14, len(xs))
            fallback = "#6e6e73" if colour == "muted" else "#0066cc"
            for x, j in zip(xs, jit, strict=True):
                out.append(f'<circle cx="{_x(x):.1f}" cy="{yc + j:.1f}" r="3" '
                           f'style="fill:var(--{colour},{fallback})" fill-opacity="0.28"/>')
            this = float(v.loc[fmt, col])
            out.append(f'<path d="M{_x(this):.1f} {yc - 9:.1f} l7 9 l-7 9 l-7 -9 z" '
                       f'style="fill:var(--{colour},{fallback});stroke:var(--plate,#ffffff)" stroke-width="1.5"/>')
        out.append(f'<line x1="{_x(truth):.1f}" y1="{top + 26}" x2="{_x(truth):.1f}" y2="{top + 134}" '
                   'style="stroke:var(--ink,#1d1d1f)" stroke-width="1.5" stroke-dasharray="4 3"/>')
        out.append(_text(_x(truth) + 6, top + 32, f"truth {truth:.2f}", 12, "ink"))
    out.append("</svg>")
    svg = "\n".join(out) + "\n"
    (C.REPORTS / "figures").mkdir(exist_ok=True)
    (C.REPORTS / "figures" / "validity_redraws.svg").write_text(svg, encoding="utf-8")
    return svg
