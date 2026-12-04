"""Recompute the spending-growth rows of the report's competition figure (Appendix E).

The award table b028_growth.csv has one row for each new award, with how far its spending grew past its
first obligation and whether its ceiling, the most the contract allows, more than doubled. This check
splits the awards by whether their market's HHI the year before was above 2,500 and writes, for each
group, the share whose spending passed 1.25, 1.5, 2 and 3 times the first obligation and the share whose
ceiling more than doubled. Awards whose market had no HHI the year before are left out.
make_appendix_figures_v7.py draws these shares.

Writes ../checks/growth_rows.csv.

Run from the repo:  python tools/check_growth_rows.py
Reads the result tables in report_inputs/. Optional argument: a fy2025-pilot
folder to read them from instead.
"""

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PILOT = Path(sys.argv[1]) if len(sys.argv) > 1 else None  # optional: a fy2025-pilot folder to read from instead
INPUTS = PILOT / ".tmp" if PILOT else HERE.parent / "report_inputs"  # the result tables
OUT = HERE.parent / "checks"
OUT.mkdir(exist_ok=True)

awards = pd.read_csv(INPUTS / "B-028" / "b028_growth.csv",
                     usecols=["growth_ratio", "ceiling_more_than_doubled", "market_hhi_year_before"])
awards = awards[awards.market_hhi_year_before.notna()]
concentrated = awards.market_hhi_year_before > 2500

measures = [(f"Spending passed {k} times the first obligation", awards.growth_ratio > k) for k in (1.25, 1.5, 2, 3)]
measures.append(("Ceiling more than doubled", awards.ceiling_more_than_doubled))  # 0 or 1; blanks are left out of the share
rows = [{"measure": name,
         "concentrated_pct": round(100 * hit[concentrated].mean(), 1),
         "other_pct": round(100 * hit[~concentrated].mean(), 1),
         "concentrated_awards": int(concentrated.sum()),
         "other_awards": int((~concentrated).sum())} for name, hit in measures]
table = pd.DataFrame(rows)
table.to_csv(OUT / "growth_rows.csv", index=False)
print(table.to_string(index=False))
