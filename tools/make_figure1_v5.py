"""Version 5: the same figure set in Times (FreeSerif, the TrueType version of the report's URW Nimbus Roman), the report's body font, on the pale panel
every report figure shares.

Make Figure 1 of the final report (figures_v5).

How the HHI scores a market: three made-up markets and the VA's outside-care
market in FY25, laid out like slides 2 and 4 of presentation deck v44. The
VA's firm shares, firm count and HHI come from the checked results table
report_inputs/B-027/b027_p4_va.csv, the same table make_report_figures.py
reads. Writes ../figures_v4/fig1_hhi_explained.pdf at the report's text width
(6.75 inches), for a figure that spans both columns.

Run from the repo:  python tools/make_figure1_v5.py
Reads the result tables in report_inputs/. Optional argument: a fy2025-pilot
folder to read them from instead.
"""
import sys
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for _f in sorted(Path('/usr/share/fonts/truetype/freefont').glob('FreeSerif*.ttf')):
    font_manager.fontManager.addfont(str(_f))  # FreeSerif: Times (URW Nimbus Roman, the report's body font) as TrueType, which embeds cleanly in PDF
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
PILOT = Path(sys.argv[1]) if len(sys.argv) > 1 else None  # optional: a fy2025-pilot folder to read from instead
INPUTS = PILOT / ".tmp" if PILOT else HERE.parent / "report_inputs"  # the result tables
OUT = HERE.parent / "figures_v5"
OUT.mkdir(exist_ok=True)

ORANGE, LORANGE_BG = "#C8501E", "#FBEAE3"
NAVY = "#1F2A44"
BLOCK, SMALL, SCALE_LO = "#D6DAE1", "#8C93A3", "#E0E4EA"  # scale darker so it shows on the pale panel

plt.rcParams.update({
    "font.family": "FreeSerif", "mathtext.fontset": "custom", "mathtext.rm": "FreeSerif", "mathtext.it": "FreeSerif:italic", "mathtext.bf": "FreeSerif:bold",
    "savefig.dpi": 400, "savefig.bbox": "standard", "figure.facecolor": "#F1F3F6", "savefig.facecolor": "#F1F3F6", "axes.facecolor": "#F1F3F6", "pdf.fonttype": 42,
})


def main():
    va_all = pd.read_csv(INPUTS / "B-027" / "b027_p4_va.csv")
    v25 = va_all[va_all.market.str.startswith("VA outside care (Q201, G007, Q999")
                 & (va_all.fiscal_year == 2025)].iloc[0]
    optum, triwest = float(v25.top1_share_pct), float(v25.top2_share_pct)
    n_firms, va_hhi = int(v25.families_with_positive_net), float(v25.hhi)
    others, n_others = 100 - optum - triwest, n_firms - 2

    rows = [("A", "Five equal firms", [20] * 5, "5 × 20² =", "2,000", False),
            ("B", "Four equal firms", [25] * 4, "4 × 25² =", "2,500", False),
            ("C", "One at 80%, four at 5%", [80] + [5] * 4, "80² + 4 × 5² =", "6,500", False),
            ("D", "VA outside care (real)", [optum, triwest, others],
             f"{optum:.1f}² + {triwest:.1f}² + others ≈", f"{int(va_hhi + 0.5):,}", True)]

    fig = plt.figure(figsize=(6.75, 2.02))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(-1.98, 4.42)
    ax.axis("off")
    x0, x1, bh, step, hy = 30.0, 63.0, 0.52, 0.8, 4.2

    ax.text(3.4, hy, "Example market", fontsize=8, color=NAVY, va="center", weight="bold")
    ax.text(x0, hy, "Each block is one firm", fontsize=8, color=NAVY, va="center", weight="bold")
    ax.text(88.6, hy, "Calculation", fontsize=8, color=NAVY, va="center", ha="right", weight="bold")
    ax.text(90.0, hy, "Score", fontsize=8, color=NAVY, va="center", weight="bold")

    for i, (letter, label, shares, calc, score, real) in enumerate(rows):
        y = 3.55 - i * step
        ax.scatter([1.7], [y], s=95, color=ORANGE if real else NAVY, zorder=3)
        ax.text(1.7, y, letter, color="white", fontsize=7, ha="center", va="center", weight="bold", zorder=4)
        ax.text(3.4, y, label, fontsize=9, color=NAVY, va="center", weight="bold" if real else "normal")
        left = x0
        for j, s in enumerate(shares):
            w = (x1 - x0) * s / 100
            if real:
                colour = [ORANGE, NAVY, SMALL][j]
            elif letter == "C":
                colour = NAVY if j == 0 else SMALL
            else:
                colour = BLOCK
            ax.add_patch(Rectangle((left, y - bh / 2), w, bh, facecolor=colour, edgecolor="white", linewidth=1.0))
            left += w
        ax.text(88.6, y, calc, fontsize=8, color=NAVY, va="center", ha="right")
        ax.text(90.0, y, score, fontsize=10.5, color=ORANGE if real else NAVY, va="center", weight="bold")
        if real:
            ax.text(x0 + 1.0, y, f"Optum {optum:.0f}%", color="white", fontsize=8, va="center", ha="left", weight="bold")
            xt = x0 + (x1 - x0) * optum / 100
            ax.text(xt + 0.9, y, f"TriWest {triwest:.0f}%", color="white", fontsize=7, va="center", ha="left", weight="bold")
            # Call out the small firms in the last few points, as on slide 2.
            xg = x0 + (x1 - x0) * (optum + triwest + others / 2) / 100
            ty = y - bh / 2 - 0.36
            ax.plot([xg, xg, xg - 1.2], [y - bh / 2, ty, ty], color=NAVY, lw=0.7)
            ax.text(xg - 1.6, ty, rf"$\mathbf{{{n_others}\ other\ firms}}$ share the last {others:.0f}%",
                    fontsize=8, color=NAVY, va="center", ha="right")

    # The scale at the bottom, 0 to 10,000, shaded above the 2,500 cutoff.
    sy, sh, s0, s1 = -1.2, 0.4, x0, 97.0

    def sx(v):
        return s0 + (s1 - s0) * v / 10000

    ax.add_patch(Rectangle((s0, sy - sh / 2), sx(2500) - s0, sh, facecolor=SCALE_LO, edgecolor="none"))
    ax.add_patch(Rectangle((sx(2500), sy - sh / 2), s1 - sx(2500), sh, facecolor=LORANGE_BG, edgecolor="none"))
    ax.text(sx(2500) + 0.8, sy, "highly concentrated, above 2,500", fontsize=8, color=NAVY, va="center")
    for v, lab, ha in ((0, "0", "left"), (2500, "2,500", "center"), (10000, "10,000", "right")):
        ax.text(sx(v), sy - sh / 2 - 0.08, lab, fontsize=7, color=NAVY, ha=ha, va="top")
    for letter, v, real in (("A", 2000, False), ("B", 2500, False), ("D", va_hhi, True), ("C", 6500, False)):
        dx = -0.9 if letter == "A" else (0.9 if letter == "B" else 0)
        ax.scatter([sx(v) + dx], [sy + 0.5], s=95, color=ORANGE if real else NAVY, zorder=3)
        ax.text(sx(v) + dx, sy + 0.5, letter, color="white", fontsize=7, ha="center", va="center", weight="bold", zorder=4)
    ax.text(3.4, sy + 0.12, "Each score on the scale", fontsize=8, color=NAVY, va="center", weight="bold")
    ax.text(3.4, sy - 0.3, "10,000 means one firm has it all", fontsize=7, color=NAVY, va="center")

    fig.savefig(OUT / "fig1_hhi_explained.pdf")
    print(f"wrote {OUT / 'fig1_hhi_explained.pdf'}: VA FY25 Optum {optum}%, TriWest {triwest}%, "
          f"{n_others} other firms with {others:.2f}%, HHI {va_hhi}")


if __name__ == "__main__":
    main()
