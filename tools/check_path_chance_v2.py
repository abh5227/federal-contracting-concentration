"""Check the market paths in report Section 3.2 against three ways of scrambling the years.

Uses the same market-year table (report_inputs/B-030/b030_market_years.csv)
and the same path rules (classify() in make_report_figures.py, report Appendix C)
as Figure 4. For the 6,826 markets scored in every year from FY12 to FY20 it
compares the actual share that rose and held, and the share with a one-year
jump, against:

  1. the plain shuffle of each market's years, as in the report (20,000 draws,
     the same number as Figure 4 and Appendix C; version 1 used 2,000),
  2. a rotation of each market's years to a random start year, wrapping
     around, which keeps neighboring years together (20,000 draws),
  3. the three three-year blocks of each market reordered (20,000 draws).

p is (1 + the number of draws at least as extreme) / (draws + 1), one-sided.
Writes ../checks/path_chance_checks_v2.csv. Version 1's file is left as it was.

Run from the repo:  python tools/check_path_chance_v2.py
Reads the result tables in report_inputs/. Optional argument: a fy2025-pilot
folder to read them from instead.
"""
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PILOT = Path(sys.argv[1]) if len(sys.argv) > 1 else None  # optional: a fy2025-pilot folder to read from instead
INPUTS = PILOT / ".tmp" if PILOT else HERE.parent / "report_inputs"  # the result tables
OUT = HERE.parent / "checks"
OUT.mkdir(exist_ok=True)
SEED = 20261203

figs = runpy.run_path(str(HERE / "make_report_figures.py"), run_name="rules_only")
classify, GROUPS = figs["classify"], figs["GROUPS"]
ROSE = GROUPS["Rose and held"]
JUMP = GROUPS["One-year jump,\nthen fell back"]

my = pd.read_csv(INPUTS / "B-030" / "b030_market_years.csv", dtype={"agency": str, "market": str}, low_memory=False)
d = my[(my.fiscal_year >= 2012) & (my.fiscal_year <= 2020)]
H = d.pivot_table(index=["agency", "market"], columns="fiscal_year", values="hhi").dropna().values.astype(float)
n = len(H)
rows = np.arange(n)[:, None]
ORDERS = np.array([[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]])


def shares(Hx):
    lab = classify(Hx)
    return 100 * np.isin(lab, ROSE).mean(), 100 * np.isin(lab, JUMP).mean()


def plain(rng):
    return rng.permuted(H, axis=1)


def rotate(rng):
    k = rng.integers(0, 9, size=n)
    return H[rows, (np.arange(9)[None, :] + k[:, None]) % 9]


def blocks(rng):
    order = ORDERS[rng.integers(0, 6, size=n)]
    idx = (order[:, :, None] * 3 + np.arange(3)[None, None, :]).reshape(n, 9)
    return H[rows, idx]


real_rose, real_jump = shares(H)
out = []
for name, scramble, reps in (("plain shuffle (as in the report)", plain, 20000),
                             ("rotation: random start year, wrapping around", rotate, 20000),
                             ("three-year blocks reordered", blocks, 20000)):
    rng = np.random.default_rng(SEED)
    s = np.array([shares(scramble(rng)) for _ in range(reps)])
    rose, jump = s[:, 0], s[:, 1]
    out.append({"check": name, "draws": reps, "markets": n,
                "rose_held_actual": round(real_rose, 2), "rose_held_mean": round(rose.mean(), 2),
                "rose_held_2.5pct": round(np.percentile(rose, 2.5), 2), "rose_held_97.5pct": round(np.percentile(rose, 97.5), 2),
                "rose_held_max": round(rose.max(), 2), "p_rose_held": (1 + (rose >= real_rose).sum()) / (reps + 1),
                "markets_above_chance": int(round((real_rose - rose.mean()) / 100 * n)),
                "jump_actual": round(real_jump, 2), "jump_mean": round(jump.mean(), 2),
                "jump_2.5pct": round(np.percentile(jump, 2.5), 2), "jump_97.5pct": round(np.percentile(jump, 97.5), 2),
                "p_jump_as_few": (1 + (jump <= real_jump).sum()) / (reps + 1)})
res = pd.DataFrame(out)
res.to_csv(OUT / "path_chance_checks_v2.csv", index=False)
print(res.T.to_string())
print("wrote", OUT / "path_chance_checks_v2.csv")
