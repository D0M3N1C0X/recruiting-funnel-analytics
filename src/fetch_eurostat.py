"""
Refreshes the Eurostat snapshots in data/public/eurostat. Optional: the pipeline reads the snapshots and never calls
the API, so a rebuild does not depend on the API being up or unchanged. After a refresh, update PUBLIC_SHA256 in
config.py (the run refuses snapshots it does not know) and rebuild.

    python src/fetch_eurostat.py

Uses curl, which carries the system's certificates on macOS.
"""
import hashlib
import subprocess
from datetime import date

import config as C

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
GEO = "&".join(f"geo={g}" for g in [*C.COUNTRIES, "EU27_2020"])
QUERIES = {
    # unemployed people in one quarter who are employed in the next, as % of the unemployed, by sex
    "lfsi_long_q": f"format=JSON&lang=EN&{GEO}&wstatus=UNE_EMP&unit=PC_UNE&s_adj=NSA",
    # unemployed people by age and how long they have been looking
    "lfsa_ugad": f"format=JSON&lang=EN&{GEO}&sex=T&sinceTimePeriod=2015",
    # job vacancy rate, industry, construction and services, all employer sizes
    "jvs_q_nace2": (f"format=JSON&lang=EN&{GEO}&nace_r2=B-S&sizeclas=TOTAL&s_adj=NSA&indic_em=JVR"
                    "&sinceTimePeriod=2015-Q1"),
    # unemployment rate, 15-74, % of the labour force
    "une_rt_q": f"format=JSON&lang=EN&{GEO}&sex=T&age=Y15-74&unit=PC_ACT&s_adj=NSA&sinceTimePeriod=2015-Q1",
}


def main() -> None:
    C.EUROSTAT.mkdir(parents=True, exist_ok=True)
    lines = ["file\turl\tretrieved"]
    for name, query in QUERIES.items():
        url = f"{API}/{name}?{query}"
        path = C.EUROSTAT / f"{name}.json"
        subprocess.run(["curl", "-sf", "--max-time", "120", "-o", str(path), url], check=True)
        lines.append(f"{name}\t{url}\t{date.today().isoformat()}")
        print(f"{name} saved, sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
    (C.EUROSTAT / "SOURCES.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
