"""Builds the published site in site/: the report, the workbook, the brief and the browser tools with their samples.

    python3 tools/build_site.py [folder]

The page publishes from it, and the browser tests run against it, so what is tested is what goes online.
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = {
    "sample_interview_cards.csv": "interview_cards.csv",
    "sample_hire_results.csv": "hire_results.csv",
    "sample_job_search.csv": "job_search_sample.csv",
    "funnel/sample_applications.csv": "applications.csv",
}


def build(site: Path) -> None:
    if site.exists():
        shutil.rmtree(site)
    site.mkdir(parents=True)
    shutil.copy(ROOT / "reports" / "index.html", site / "index.html")
    for name in ("recruiting_funnel.xlsx", "brief.pdf", "brief.html"):
        shutil.copy(ROOT / "deliverables" / name, site / name)
    shutil.copytree(ROOT / "web", site / "tool")
    for name, source in SAMPLES.items():
        shutil.copy(ROOT / "data" / source, site / "tool" / name)
    og = ROOT / "site-assets" / "og.png"
    if og.exists():
        shutil.copy(og, site / "og.png")


if __name__ == "__main__":
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "site"
    if target != ROOT / "site" and target.exists():
        raise SystemExit(f"{target} exists: choose a new folder")
    build(target)
    print(f"Site in {target}")
