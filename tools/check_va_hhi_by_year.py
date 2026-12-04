"""The VA's outside-care market HHI in each year, FY12 to FY25.

Report Appendix G says the measure scored the VA's outside care above 2,500
in every year from FY16, four years before the period the inspector general's
dental audit covers (FY20 to May 2024). This script reads the market's yearly
HHI from two checked results tables that were built separately:

  report_inputs/B-030/b030_market_years.csv   (the market-year table)
  report_inputs/B-027/b027_p4_va.csv          (the table behind Figure 3)

Both pool product codes Q201, G007 and Q999 as one market and count firms
under the company that owns them. The script checks that the two tables agree
to within one point in every year, then writes each year's HHI, net dollars,
whether the market is above 2,500, and its two largest firms.

Writes ../checks/va_outside_care_hhi_by_year.csv.

Run from the repo:  python tools/check_va_hhi_by_year.py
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
LINE = 2500

years = pd.read_csv(INPUTS / "B-030" / "b030_market_years.csv",
                    dtype={"agency": str, "market": str}, low_memory=False)
a = years[(years["agency"] == "036") & (years["market"] == "VA outside care")]
a = a[["fiscal_year", "hhi", "market_net", "families_positive_net"]].rename(
    columns={"hhi": "hhi_market_table", "market_net": "net_dollars"})

va = pd.read_csv(INPUTS / "B-027" / "b027_p4_va.csv")
va = va[va["market"] == "VA outside care (Q201, G007, Q999 as one market)"]
b = va[["fiscal_year", "hhi", "top1_family", "top1_share_pct", "top2_family", "top2_share_pct"]].rename(
    columns={"hhi": "hhi_figure3_table"})

t = a.merge(b, on="fiscal_year", how="outer").sort_values("fiscal_year").reset_index(drop=True)
t["tables_differ_by"] = (t["hhi_market_table"] - t["hhi_figure3_table"]).abs().round(2)
t["above_2500"] = t["hhi_market_table"] > LINE
t.to_csv(OUT / "va_outside_care_hhi_by_year.csv", index=False)

assert len(t) == 14 and t["fiscal_year"].tolist() == list(range(2012, 2026)), "expected FY12 to FY25"
assert (t["tables_differ_by"] <= 1).all(), "the two tables disagree by more than one point"

first = int(t.loc[t["above_2500"], "fiscal_year"].min())
since = t[t["fiscal_year"] >= first]
print("first year above 2,500:", first)
print("above 2,500 in every year from then to FY25:", bool(since["above_2500"].all()))
print("lowest HHI from then on: %.0f (FY%02d)" % (since["hhi_market_table"].min(),
      since.loc[since["hhi_market_table"].idxmin(), "fiscal_year"] % 100))
print("largest gap between the two tables: %.2f points" % t["tables_differ_by"].max())
print(t[["fiscal_year", "hhi_market_table", "hhi_figure3_table", "net_dollars", "top1_family",
         "top1_share_pct"]].round(1).to_string(index=False))
