"""Version 5: the same figure set in Times (FreeSerif, the TrueType version of the report's URW Nimbus Roman), the report's body font, on the pale panel
every report figure shares.

Make Figure 2 of the final report (figures_v5).

Share of civilian contract dollars in highly concentrated markets (HHI above
2,500), FY08 to FY25, for all civilian agencies and with every VA market left
out, laid out like slide 9 of presentation deck v44. The yearly shares come
from the checked results table report_inputs/B-027/b027_p3_series.csv, the
same table make_report_figures.py reads. Dashed lines are least-squares straight
lines through the 18 years ("Average increase"). Writes
../figures_v5/fig2_share_by_year.pdf at the report's column width (3.25 inches).

Run from the repo:  python tools/make_figure2_v5.py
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
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
PILOT = Path(sys.argv[1]) if len(sys.argv) > 1 else None  # optional: a fy2025-pilot folder to read from instead
INPUTS = PILOT / ".tmp" if PILOT else HERE.parent / "report_inputs"  # the result tables
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "figures_v5"
OUT.mkdir(exist_ok=True)

ORANGE, NAVY, BLUEGRAY = "#C8501E", "#1F2A44", "#8C93A3"
TEXT_GRAY = "#636873"  # gray-blue for text, 4.5:1 or more on the panel; lines stay #8C93A3
MGRAY, GRID, DGRAY = "#BDBDBD", "#E6E8EC", "#555555"
plt.rcParams.update({
    "font.family": "FreeSerif", "mathtext.fontset": "custom", "mathtext.rm": "FreeSerif", "mathtext.it": "FreeSerif:italic", "mathtext.bf": "FreeSerif:bold", "pdf.fonttype": 42,
    "font.size": 9, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "xtick.direction": "out",
    "savefig.bbox": "standard", "figure.facecolor": "#F1F3F6", "savefig.facecolor": "#F1F3F6", "axes.facecolor": "#F1F3F6",
})

series = pd.read_csv(INPUTS / "B-027" / "b027_p3_series.csv")
years = series["fiscal_year"].to_numpy(dtype=float)
all_civ = series["all civilian"].to_numpy()
no_va = series["without VA (agency 036)"].to_numpy()

fig = plt.figure(figsize=(3.25, 2.45))
ax = fig.add_axes([0.115, 0.165, 0.735, 0.665])
ax.yaxis.grid(True, color=GRID, lw=0.6)
ax.set_axisbelow(True)

for x in (2011.5, 2020.5):  # FY12 and FY21 product code changes
    ax.axvline(x, color=MGRAY, lw=0.6, ls=":", zorder=1)
    ax.text(x + 0.2, 30.6, "codes changed", fontsize=7, color=TEXT_GRAY, ha="left", va="bottom")

for values, colour, width, size in ((no_va, BLUEGRAY, 1.2, 2.4), (all_civ, ORANGE, 1.6, 2.8)):
    ax.plot(years, values, color=colour, lw=width, marker="o", ms=size, zorder=3)
    slope, intercept = np.polyfit(years, values, 1)
    ax.plot(years, slope * years + intercept, color=colour, lw=0.9, ls=(0, (3, 2)), zorder=2)
    print(f"average increase: {slope:.2f} a year")

ax.text(2008, 45.2, f"{all_civ[0]:.1f}%", color=ORANGE, fontsize=8, va="bottom", ha="center", weight="bold")
ax.text(2025.6, all_civ[-1], f"{all_civ[-1]:.1f}%", color=ORANGE, fontsize=8, va="center", ha="left",
        weight="bold", clip_on=False)
ax.text(2025.6, no_va[-1], f"{no_va[-1]:.1f}%", color=TEXT_GRAY, fontsize=8, va="center", ha="left",
        weight="bold", clip_on=False)

ax.set_xlim(2007.3, 2025.5)
ticks = [2008, 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024]
ax.set_xticks(ticks)
ax.set_xticklabels([f"'{str(y)[2:]}" for y in ticks])
ax.set_xlabel("Fiscal year", labelpad=2)
ax.set_ylim(30, 60)
ax.set_yticks([30, 40, 50, 60])
ax.set_yticklabels(["30%", "40%", "50%", "60%"])
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="y", length=0)

fig.text(0.02, 0.985, "% of civilian contract dollars in highly concentrated\nmarkets (HHI above 2,500)",
         fontsize=8, color=NAVY, weight="bold", ha="left", va="top", linespacing=1.15)
legend = ax.legend(
    handles=[Line2D([], [], color=ORANGE, lw=1.6, marker="o", ms=2.8, label="All civilian agencies"),
             Line2D([], [], color=BLUEGRAY, lw=1.2, marker="o", ms=2.4, label="Without the VA"),
             Line2D([], [], color=DGRAY, lw=0.9, ls=(0, (3, 2)), label="Average increase")],
    loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=1, fontsize=7, frameon=True, facecolor="#F1F3F6",
    edgecolor="none", framealpha=1.0, borderpad=0.25, handlelength=1.5, handletextpad=0.4,
    labelspacing=0.25, borderaxespad=0.15)
legend.set_zorder(5)

out = OUT / "fig2_share_by_year.pdf"
fig.savefig(out, metadata={"CreationDate": None})
plt.close(fig)
print(f"wrote {out}")
