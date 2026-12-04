"""Version 5: the same figure set in Times (FreeSerif, the TrueType version of the report's URW Nimbus Roman), the report's body font, on the pale panel
every report figure shares.

Make Figure 3 of the final report (figures_v5).

VA spending on outside care by fiscal year, FY12 to FY25. Contract dollars in
the VA's outside-care market (codes Q201, G007 and Q999 counted as one market)
come from the checked results table report_inputs/B-027/b027_p4_va.csv,
split into each year's top two firms and all other firms by their shares. The
light, dashed top of a bar ("Other outside care") is the VA's published total
for all outside care minus those contract dollars, in years with a published
total (report Table I1). Dollars are before inflation. Writes
../figures_v4/fig3_va_outside_care.pdf at the report's column width (3.25
inches).

Run from the repo:  python tools/make_figure3_v5.py
Reads the result tables in report_inputs/. Optional arguments: a fy2025-pilot
folder to read them from instead, and an output folder.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for _f in sorted(Path('/usr/share/fonts/truetype/freefont').glob('FreeSerif*.ttf')):
    font_manager.fontManager.addfont(str(_f))  # FreeSerif: Times (URW Nimbus Roman, the report's body font) as TrueType, which embeds cleanly in PDF
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
PILOT = Path(sys.argv[1]) if len(sys.argv) > 1 else None  # optional: a fy2025-pilot folder to read from instead
INPUTS = PILOT / ".tmp" if PILOT else HERE.parent / "report_inputs"  # the result tables
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "figures_v5"
OUT.mkdir(exist_ok=True)

ORANGE, NAVY, BLUEGRAY, LIGHT, GRID = "#C8501E", "#1F2A44", "#8C93A3", "#E3E6EB", "#E6E8EC"
plt.rcParams.update({
    "font.family": "FreeSerif", "mathtext.fontset": "custom", "mathtext.rm": "FreeSerif", "mathtext.it": "FreeSerif:italic", "mathtext.bf": "FreeSerif:bold", "pdf.fonttype": 42,
    "font.size": 9, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "xtick.direction": "out",
    "savefig.bbox": "standard", "figure.facecolor": "#F1F3F6", "savefig.facecolor": "#F1F3F6", "axes.facecolor": "#F1F3F6",
})

# Published totals for all VA outside care, $ billion (report Table I1 and its sources)
PUBLISHED = {2012: 4.48, 2013: 4.8, 2014: 8.2, 2015: 8.9, 2016: 12.3, 2017: 13.6, 2018: 14.9,
             2019: 13.6, 2021: 17.6, 2023: 26.7, 2025: 36.0}

va_all = pd.read_csv(INPUTS / "B-027" / "b027_p4_va.csv")
va = va_all[va_all["market"].str.startswith("VA outside care (Q201, G007, Q999")
            & (va_all["fiscal_year"] >= 2012)].sort_values("fiscal_year")
years = va["fiscal_year"].to_numpy()
dollars = va["dollars"].to_numpy() / 1e9
top_two = dollars * (va["top1_share_pct"] + va["top2_share_pct"]).to_numpy() / 100
other = dollars - top_two
rest = np.array([max(PUBLISHED[y] - d, 0) if y in PUBLISHED else 0 for y, d in zip(years, dollars)])

fig = plt.figure(figsize=(3.25, 2.45))
ax = fig.add_axes([0.12, 0.165, 0.85, 0.665])
ax.yaxis.grid(True, color=GRID, lw=0.6)
ax.set_axisbelow(True)
ax.bar(years, top_two, color=ORANGE, width=0.72)
ax.bar(years, other, bottom=top_two, color=BLUEGRAY, width=0.72)
ax.bar(years, rest, bottom=dollars, color=LIGHT, width=0.72, edgecolor=BLUEGRAY,
       linestyle=(0, (2, 1.5)), linewidth=0.5)
for year, text in ((2012, "$4.5B"), (2018, "$14.9B"), (2025, "$36B+")):
    ax.text(year, PUBLISHED[year] + 0.8, text, ha="center", va="bottom", fontsize=7.5, color=NAVY, weight="bold")

ax.set_xlim(2011.4, 2025.6)
ticks = [2012, 2014, 2016, 2018, 2020, 2022, 2024]
ax.set_xticks(ticks)
ax.set_xticklabels([f"'{str(y)[2:]}" for y in ticks])
ax.set_xlabel("Fiscal year", labelpad=2)
ax.set_ylim(0, 40)
ax.set_yticks([0, 10, 20, 30, 40])
ax.set_yticklabels(["$0", "$10B", "$20B", "$30B", "$40B"])
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="y", length=0)

fig.text(0.02, 0.985, "VA spending on outside care from private doctors\n($ billion a year, before inflation)",
         fontsize=8, color=NAVY, weight="bold", ha="left", va="top", linespacing=1.15)
legend = ax.legend(
    handles=[Patch(facecolor=ORANGE, label="Contracts: each year’s top two firms"),
             Patch(facecolor=BLUEGRAY, label="Contracts: all other firms"),
             Patch(facecolor=LIGHT, edgecolor=BLUEGRAY, linestyle=(0, (2, 1.5)), linewidth=0.5,
                   label="Other outside care (published total minus contracts)")],
    loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=1, fontsize=7, frameon=True, facecolor="#F1F3F6",
    edgecolor="none", framealpha=1.0, borderpad=0.25, handlelength=0.9, handleheight=0.9,
    handletextpad=0.4, labelspacing=0.25, borderaxespad=0.15)
legend.set_zorder(5)

out = OUT / "fig3_va_outside_care.pdf"
fig.savefig(out, metadata={"CreationDate": None})
plt.close(fig)
print(f"FY25: contracts ${dollars[-1]:.1f}B, top two {100 * top_two[-1] / dollars[-1]:.1f}% of contract dollars;"
      f" FY12 published ${PUBLISHED[2012]}B, FY25 ${PUBLISHED[2025]}B")
print(f"wrote {out}")
