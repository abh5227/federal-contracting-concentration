"""Trace the one-year jump used as the example in report Section 3.2.

The Department of Agriculture's market for other administrative support
(agency 012, product code R699) scored 2,446 in FY17 and 610 in FY18 in the
checked market-year table. This script reads that market's contract rows for
FY17 and FY18 from the Stage 1 Parquet copy (data/parquet/layer_a/) and writes, for each year, every
firm's net dollars and share, the HHI from those shares, and the HHI without
the largest firm. It also writes the largest firm's FY17 orders by month
signed. Firms are counted by recipient name, which for this market gives the
same HHI as the report's owner grouping to within a few points.

Writes ../checks/jump_example_r699_firms.csv and
../checks/jump_example_r699_top_firm_by_month.csv. Needs pyarrow.

Run from the repo, after Stage 1:  python tools/check_jump_example.py
Optional argument: a folder that holds data/parquet/layer_a/, if not this repo.
"""
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
PILOT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent  # the repo, where Stage 1 writes data/parquet/
OUT = HERE.parent / "checks"
OUT.mkdir(exist_ok=True)
COLS = ["award_id_piid", "parent_award_id_piid", "federal_action_obligation", "action_date",
        "awarding_agency_code", "awarding_sub_agency_name", "recipient_name", "product_or_service_code"]


def market_rows(year):
    files = sorted((PILOT / "data" / "parquet" / "layer_a" / f"fy{year}").glob(f"*/FY{year}_All_Contracts_Full_*.parquet"))
    parts = [pq.read_table(f, columns=COLS, filters=[("awarding_agency_code", "=", "012"),
                                                     ("product_or_service_code", "=", "R699")]).to_pandas() for f in files]
    d = pd.concat(parts, ignore_index=True)
    d["federal_action_obligation"] = d["federal_action_obligation"].astype(float)
    return d


def hhi(net):
    pos = net[net > 0]
    return float(((100 * pos / pos.sum()) ** 2).sum())


tables, by_month = [], None
for year in (2017, 2018):
    d = market_rows(year)
    net = d.groupby("recipient_name").federal_action_obligation.sum().sort_values(ascending=False)
    pos = net[net > 0]
    t = pd.DataFrame({"fiscal_year": year, "recipient_name": net.index, "net_dollars": net.values.round(2),
                      "share_of_positive_net_pct": (100 * net / pos.sum()).where(net > 0).round(2).values})
    top = net.index[0]
    t["market_net_dollars"] = round(d.federal_action_obligation.sum(), 2)
    t["hhi"] = round(hhi(net), 1)
    t["hhi_without_largest_firm"] = round(hhi(net.drop(top)), 1)
    tables.append(t)
    if year == 2017:
        u = d[d.recipient_name == top].copy()
        u["month_signed"] = u.action_date.astype(str).str[:7]
        by_month = u.groupby("month_signed").agg(net_dollars=("federal_action_obligation", "sum"),
                                                 orders=("award_id_piid", "nunique")).reset_index()
        by_month.insert(0, "recipient_name", top)
        by_month["sub_agencies"] = "; ".join(sorted(u.awarding_sub_agency_name.dropna().unique()))
        by_month["orders_in_year"] = u.award_id_piid.nunique()
    print(year, "market net", round(d.federal_action_obligation.sum() / 1e6, 2), "M; HHI", round(hhi(net)),
          "; largest firm", top, round(100 * net.iloc[0] / pos.sum(), 1), "%; HHI without it", round(hhi(net.drop(top))))

pd.concat(tables, ignore_index=True).to_csv(OUT / "jump_example_r699_firms.csv", index=False)
by_month.to_csv(OUT / "jump_example_r699_top_firm_by_month.csv", index=False)
print(by_month.to_string(index=False))
print("wrote", OUT / "jump_example_r699_firms.csv", "and", OUT / "jump_example_r699_top_firm_by_month.csv")
