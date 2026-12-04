"""Make the appendix figures of the final report (figures_v6), for the appendix laid out question by question.

Every figure is set in Times (FreeSerif, the TrueType version of the report's URW Nimbus Roman), the report's body font, on the same pale panel, with one
meaning per colour: navy the measure, orange the focus (the VA, or the 2,500 line), slate the actual data
in a test against chance, light blue chance and nothing else, gray everything else. Every value is checked
against its source file, or against the number the report prints, before it is drawn.

  appA_pipeline       Appendix A's processing steps and checks (report text, no data file)
  appB_change         B-027 b027_top_markets.csv, b027_change_summary.csv, b027_p6_doe_three_ways.csv
  appB_top5_markets   B-027 b027_p4_largest_concentrated_markets.csv                     (as in v5)
  appB_hhi_distribution  B-030 b030_market_years.csv, weighted_quantiles in make_report_figures.py (as in v5)
  appB_kinds          B-027 b027_p9_defense_and_kinds.csv                                 (as in v5)
  appF_energy         B-027 b027_p6_doe_three_ways.csv
  appC_paths          B-027 b027_shapes.csv; the rules of classify() in make_report_figures.py
  appC_chance         B-027 b027_p3_market_test.csv, b027_p3_rise_minus_fall.csv, checks/path_chance_checks_v2.csv
  appD_models         results/q3/q3_cv_scores.csv and q3_permutation_tests.csv
  appD_shortlist      results/pred/early_warning_scores.csv
  appE_competition    B-027 b027_p8_competed.csv, and the growth rows of B-028 b028_growth.csv   (as in v5)
  appG_va             B-027 b027_p4_va.csv, checked against checks/va_outside_care_hhi_by_year.csv; the
                      dental audit's amounts as the report prints them (VA OIG 2025)

draw_all() returns the figures, so a caller can check the layout before saving.

Run from the repo:  python tools/make_appendix_figures_v6.py
Reads report_inputs/ and checks/. Optional arguments: a fy2025-pilot folder, a results folder
(holding q3/ and pred/) and an output folder.
"""
import runpy
import sys
import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.transforms as mtransforms
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Patch, Rectangle
from matplotlib import font_manager

for _f in sorted(Path("/usr/share/fonts/truetype/freefont").glob("FreeSerif*.ttf")):
    font_manager.fontManager.addfont(str(_f))  # FreeSerif: Times (URW Nimbus Roman, the report's body font) as TrueType, which embeds cleanly in PDF

HERE = Path(__file__).resolve().parent
PILOT = Path(sys.argv[1]) if len(sys.argv) > 1 else None  # optional: a fy2025-pilot folder to read from instead
INPUTS = PILOT / ".tmp" if PILOT else HERE.parent / "report_inputs"  # the result tables
RESULTS = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "report_inputs"
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else HERE.parent / "figures_v6"
B027 = INPUTS / "B-027"
CHECKS = HERE.parent / "checks"

ORANGE, NAVY, SLATE, GRAYDOT = "#C8501E", "#1F2A44", "#46597A", "#8C93A3"
LIGHT, CHANCE_DARK, RULE, GRID, DGRAY = "#A9C6E6", "#3B6EA5", "#9AA1AD", "#FFFFFF", "#4A4F57"
XLNAVY, LNAVY, LGRAY, PORANGE = "#DCE3EE", "#B9C5DA", "#CDD1D8", "#F8E3D6"
MGRAY_LINE = "#C4C8CF"
PANEL = "#F1F3F6"
W = 6.3
FT, FL, FV, FS = 10, 9, 8.5, 8
RC = {"font.family": "FreeSerif", "mathtext.fontset": "custom", "mathtext.rm": "FreeSerif",
      "mathtext.it": "FreeSerif:italic", "mathtext.bf": "FreeSerif:bold", "axes.facecolor": "none",
      "figure.facecolor": PANEL, "pdf.fonttype": 42, "font.size": FL,
      "axes.labelsize": FS, "xtick.labelsize": FS, "ytick.labelsize": FS, "axes.linewidth": 0.6,
      "xtick.major.width": 0.6, "xtick.major.size": 2.5, "savefig.bbox": "standard"}
SAVE = dict(facecolor=PANEL, bbox_inches="tight", pad_inches=0.16)


def close(a, b, tol, what):
    assert abs(a - b) <= tol, (what, a, b)


def title(fig, text):
    fig.text(0.0, 0.985, text, fontsize=FT, color=NAVY, weight="bold", ha="left", va="top")


def rowt(fig, ax):
    """x in figure fraction, y in the axes' data units: for columns of text beside a chart."""
    return mtransforms.blended_transform_factory(fig.transFigure, ax.transData)


def header(fig, ax, y, cols, x0=0.0, x1=1.0):
    t = rowt(fig, ax)
    for x, text, ha in cols:
        fig.text(x, y, text, transform=t, ha=ha, va="bottom", fontsize=FS, color=NAVY, weight="bold")
    fig.add_artist(Line2D([x0, x1], [y - 0.12, y - 0.12], transform=t, color=RULE, lw=0.6))


def bare(ax):
    for side in ax.spines.values():
        side.set_visible(False)
    ax.tick_params(length=0)


def inches(fig):
    return fig.dpi_scale_trans


def wrap(text, width):
    return "\n".join(textwrap.wrap(text, width))


# ================================================================ A: the pipeline and its checks
def pipeline():
    steps = [("Download", "18 yearly contract files, FY08 to FY25, as 97 CSV files",
              "Rows and dollars match the published files exactly"),
             ("Convert", "To Parquet, a compressed column format",
              "Two separate readers agree on every file's rows, dollars and checksum"),
             ("Check rows", "62 rules for missing, impossible or inconsistent values",
              "Flagged rows are kept and logged"),
             ("Compare totals", "Our yearly totals against those GAO and GSA publish",
              "Within 2% of GAO in every year it publishes a figure"),
             ("Fix known errors", "Net five reversed entries and hold out two \\$10 billion Mint rows",
              "Placeholder names stay out of the HHI, and every change is logged"),
             ("Group firms", "Firms grouped by owner, and product codes linked across FY12 and FY21",
              "Fixing 11 of 27 sampled firm placements leaves the measure unchanged"),
             ("Score markets", "The HHI of each agency and product code, every year",
              "Every year's rows and dollars add back to the converted files")]
    rebuild = ("Rebuild", "The whole pipeline rebuilt with separate code",
               "Matches the main measure within 0.25 cents of every dollar, in every year")
    M = 0.16                                  # panel margin on the left, right and bottom, so no card touches the edge
    GAPX, GAPY, CW, CH, TOP = 0.2, 0.34, (W - 2 * M - 3 * 0.2) / 4, 1.46, 0.36
    H = TOP + 2 * CH + GAPY + M
    fig = plt.figure(figsize=(W, H))
    T = inches(fig)
    title(fig, "Every step from the raw contract files to the market scores ends in a check")
    WRAP = 24                                 # keeps every line inside the narrower cards

    def card(i, x, ytop, name, what, check, dark=False):
        face, ink, sub = (NAVY, "white", "#DCE3EE") if dark else ("white", NAVY, SLATE)
        fig.add_artist(FancyBboxPatch((x, ytop - CH), CW, CH, boxstyle="round,pad=0,rounding_size=0.05",
                                      transform=T, facecolor=face, edgecolor="none" if dark else "#D5DAE2", lw=0.6))
        if not dark:
            fig.add_artist(Circle((x + 0.15, ytop - 0.16), 0.09, transform=T, facecolor=NAVY, edgecolor="none"))
            fig.text(x + 0.15, ytop - 0.165, str(i), transform=T, ha="center", va="center", fontsize=FS,
                     color="white", weight="bold")
        fig.text(x + (0.3 if not dark else 0.1), ytop - 0.16, name, transform=T, ha="left", va="center",
                 fontsize=FL, color=ink, weight="bold")
        fig.text(x + 0.1, ytop - 0.33, wrap(what, WRAP), transform=T, ha="left", va="top", fontsize=FS,
                 color=ink, linespacing=1.15)
        n_what = len(textwrap.wrap(what, WRAP))
        yc = ytop - 0.33 - n_what * 0.135 - 0.07
        fig.text(x + 0.1, yc, wrap("Check: " + check, WRAP), transform=T, ha="left", va="top", fontsize=FS,
                 color=sub, style="italic", linespacing=1.15)

    y1 = H - TOP
    y2 = y1 - CH - GAPY
    xs = [M + i * (CW + GAPX) for i in range(4)]
    for i, (name, what, check) in enumerate(steps[:4]):
        card(i + 1, xs[i], y1, name, what, check)
    for i, (name, what, check) in enumerate(steps[4:]):
        card(i + 5, xs[i], y2, name, what, check)
    card(0, xs[3], y2, *rebuild, dark=True)
    arrow = dict(arrowstyle="-|>", mutation_scale=7, color=SLATE, lw=0.9, shrinkA=0, shrinkB=0)
    for row_y, count in ((y1, 4), (y2, 3)):
        for i in range(count - 1):
            fig.add_artist(FancyArrowPatch((xs[i] + CW + 0.03, row_y - CH / 2), (xs[i + 1] - 0.03, row_y - CH / 2),
                                           transform=T, **arrow))
    # from step 4 down and back to step 5
    yb = y1 - CH - GAPY / 2
    fig.add_artist(Line2D([xs[3] + CW / 2, xs[3] + CW / 2, xs[0] + CW / 2], [y1 - CH - 0.03, yb, yb],
                          transform=T, color=SLATE, lw=0.9))
    fig.add_artist(FancyArrowPatch((xs[0] + CW / 2, yb), (xs[0] + CW / 2, y2 + 0.03), transform=T, **arrow))
    return {"appA_pipeline": fig}


# ================================================================ B: where the gain came from
def change():
    tm = pd.read_csv(B027 / "b027_top_markets.csv", dtype={"agency": str})
    cs = pd.read_csv(B027 / "b027_change_summary.csv")
    p6 = pd.read_csv(B027 / "b027_p6_doe_three_ways.csv")
    full = "FY2012 to FY2014 against FY2023 to FY2025"
    names = {"VA outside care": ("VA outside care", "Q201, G007, Q999"), "M199": ("Energy site management", "M199"),
             "Q403": ("VA medical screening", "Q403"), "Y1PZ": ("Homeland Security construction", "Y1PZ"),
             "R499": ("Energy professional support", "R499")}
    top = tm[tm.windows == full].sort_values("rank").head(5)
    s = cs[(cs.windows == full) & (cs.ranking == "whole change")].iloc[0]
    rows = [(names[r.market][0], names[r.market][1], r.whole_change_points, r.market == "VA outside care")
            for _, r in top.iterrows()]
    other, total = s.outside_top_5_points, s.total_points
    close(rows[0][2], 9.7, 0.05, "VA's part"); close(s.top_5_points, 17.3, 0.05, "five markets")
    close(other, -4.5, 0.05, "all others"); close(total, 12.7, 0.05, "whole change")  # Table C1 v57, "Change by market"
    close(sum(r[2] for r in rows) + other, total, 0.01, "parts add up")

    main = p6[p6.version.str.startswith("Part 35 main")].iloc[0]
    pairs = [("FY12 to FY14, then FY18 to FY20", "fy2012_2014_vs_fy2018_2020", (3.4, 0.4, 2.4, 0.6)),
             ("FY18 to FY20, then FY23 to FY25", None, (9.3, 5.1, 2.4, 1.8)),
             ("FY12 to FY14, then FY23 to FY25", "fy2012_2014_vs_fy2023_2025", (12.7, 3.2, 8.4, 1.2))]
    parts = []
    for label, key, printed in pairs:
        if key:
            v = (main[f"{key}_change_points"], main[f"{key}_money_moving"], main[f"{key}_markets_changing"],
                 main[f"{key}_markets_appearing_or_ending"])
        else:
            w = cs[cs.windows == "FY2018 to FY2020 against FY2023 to FY2025"].set_index("ranking").total_points
            v = (w["whole change"], w["money moving"], w["markets changing"], w["markets appearing or ending"])
        for got, want in zip(v, printed):
            close(got, want, 0.05, label)  # Table C2 in v57
        parts.append((label, *v))

    ROW = 0.25
    na, nb = len(rows) + 2, len(parts)
    H = 0.62 + na * ROW + 0.42 + 0.5 + nb * ROW + 0.3
    fig = plt.figure(figsize=(W, H))
    title(fig, "Where the gain in the share of dollars in highly concentrated markets came from")
    # --- panel a: by market (a waterfall)
    fig.text(0.0, 1 - 0.36 / H, "By market, FY12 to FY14 against FY23 to FY25, cents of every civilian dollar",
             fontsize=FL, color=NAVY, weight="bold", va="top")
    ax = fig.add_axes([0.47, 1 - (0.62 + na * ROW) / H, 0.45, na * ROW / H])
    t = rowt(fig, ax)
    run = 0.0
    labels = rows + [("All other markets", "", other, False)]
    for i, (name, code, v, va) in enumerate(labels):
        y = na - 1 - i
        colour = ORANGE if va else (GRAYDOT if name == "All other markets" else SLATE)
        lo, hi = min(run, run + v), max(run, run + v)
        ax.barh(y, hi - lo, left=lo, height=0.6, color=colour, lw=0)
        ax.text(hi + 0.25, y, f"{v:+.1f}".replace("-", "−"), va="center", ha="left", fontsize=FV,
                color=NAVY, weight="bold")
        if i > 0:
            ax.plot([run, run], [y + 0.3, y + 1 - 0.3], color=RULE, lw=0.6, ls=(0, (1.5, 1.5)))
        run += v
        fig.text(0.0, y, name, transform=t, va="center", ha="left", fontsize=FL, color=ORANGE if va else NAVY)
        if code:
            fig.text(0.285, y, code, transform=t, va="center", ha="left", fontsize=FS, color=DGRAY)
    y = 0
    ax.plot([run, run], [y + 0.3, y + 1 - 0.3], color=RULE, lw=0.6, ls=(0, (1.5, 1.5)))
    ax.barh(y, total, height=0.6, color=NAVY, lw=0)
    ax.text(total + 0.25, y, f"{total:.1f}", va="center", ha="left", fontsize=FV, color=NAVY, weight="bold")
    fig.text(0.0, y, "Whole change", transform=t, va="center", ha="left", fontsize=FL, color=NAVY, weight="bold")
    ax.set_xlim(0, 19.5)
    ax.set_ylim(-0.5, na - 0.5)
    ax.set_xticks([0, 5, 10, 15])
    ax.set_yticks([])
    ax.xaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    bare(ax)
    ax.tick_params(axis="x", pad=1.5)
    # --- panel b: by kind of change
    yb_top = 0.62 + na * ROW + 0.42
    fig.text(0.0, 1 - yb_top / H, "By kind of change, each pair of periods, cents of every civilian dollar",
             fontsize=FL, color=NAVY, weight="bold", va="top")
    axb = fig.add_axes([0.47, 1 - (yb_top + 0.5 + nb * ROW) / H, 0.45 * 13.5 / 19.5, nb * ROW / H])
    tb = rowt(fig, axb)
    kinds = [("Markets crossing 2,500", NAVY, "white"), ("Money moving", GRAYDOT, "white"),
             ("Markets that began or ended", LGRAY, NAVY)]
    for i, (label, whole, money, crossing, began) in enumerate(parts):
        y = nb - 1 - i
        left = 0.0
        for (kname, colour, ink), v in zip(kinds, (crossing, money, began)):
            axb.barh(y, v, left=left, height=0.6, color=colour, lw=0, edgecolor=PANEL)
            if v >= 0.9:
                axb.text(left + v / 2, y, f"{v:.1f}", ha="center", va="center", fontsize=FS, color=ink)
            left += v
        small = [f"{short} {v:.1f}" for short, v in (("crossing", crossing), ("money moving", money),
                                                      ("began or ended", began)) if v < 0.9]
        axb.text(whole + 0.25, y, f"{whole:.1f}", va="center", ha="left", fontsize=FV, color=NAVY, weight="bold")
        if small:  # parts too thin to label inside the bar, named beside the total
            axb.text(whole + 1.85, y, "(" + ", ".join(small) + ")", va="center", ha="left", fontsize=FS, color=DGRAY)
        fig.text(0.0, y, label, transform=tb, va="center", ha="left", fontsize=FL, color=NAVY)
    axb.set_xlim(0, 13.5)
    axb.set_ylim(-0.5, nb - 0.5)
    axb.set_xticks([0, 5, 10])
    axb.set_yticks([])
    axb.xaxis.grid(True, color=GRID, lw=0.6)
    axb.set_axisbelow(True)
    bare(axb)
    axb.tick_params(axis="x", pad=1.5)
    fig.legend(handles=[Patch(facecolor=c, label=k) for k, c, _ in kinds], loc="upper left",
               bbox_to_anchor=(0.0, 1 - (yb_top + 0.17) / H), ncol=3, fontsize=FS, frameon=False,
               handlelength=1.0, handleheight=0.8, handletextpad=0.35, columnspacing=1.2, borderaxespad=0)
    return {"appB_change": fig, "_parts": parts}


# ================================================================ B: five largest markets (as in v5)
def top5():
    d = pd.read_csv(B027 / "b027_p4_largest_concentrated_markets.csv", dtype={"agency": str})
    d = d[d.fiscal_year == 2025].sort_values("rank")
    names = {"VA outside care": ("VA outside care", "Q201, G007, Q999", "Optum"),
             "M199": ("Energy site management", "M199", "Honeywell"),
             "6505": ("VA drugs", "6505", "McKesson"),
             "Q403": ("VA medical screening", "Q403", "Leidos"),
             "Y1PZ": ("Homeland Security construction", "Y1PZ", "BCCG joint venture")}
    printed = {"VA outside care": (34.1, 65.9), "M199": (18.4, 42.2), "6505": (11.7, 98.0),
               "Q403": (8.1, 34.4), "Y1PZ": (5.1, 60.9)}
    rows = []
    for _, r in d.iterrows():
        name, code, firm = names[r.market]
        close(r.dollars / 1e9, printed[r.market][0], 0.05, r.market)
        close(r.top_family_share_pct, printed[r.market][1], 0.05, r.market)
        rows.append((name, code, firm, r.dollars / 1e9, int(r.hhi + 0.5), r.top_family_share_pct, r.agency == "036"))
    close(sum(r[3] for r in rows), 77.4, 0.05, "five markets total")
    n = len(rows)
    fig = plt.figure(figsize=(W, 2.05))
    ax = fig.add_axes([0.465, 0.02, 0.205, 0.70])
    X_NAME, X_CODE, X_HHI, X_FIRM = 0.0, 0.29, 0.755, 0.785
    t = rowt(fig, ax)
    for i, (name, code, firm, usd, hhi, share, va) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y, usd, height=0.58, color=ORANGE if va else SLATE, lw=0)
        ax.text(usd + 0.7, y, f"\\${usd:.1f}B", va="center", ha="left", fontsize=FV, color=NAVY, weight="bold")
        fig.text(X_NAME, y, name, transform=t, va="center", ha="left", fontsize=FL, color=ORANGE if va else NAVY)
        fig.text(X_CODE, y, code, transform=t, va="center", ha="left", fontsize=FS, color=DGRAY)
        fig.text(X_HHI, y, f"{hhi:,}", transform=t, va="center", ha="right", fontsize=FV, color=NAVY)
        fig.text(X_FIRM, y, f"{firm}, {share:.1f}%", transform=t, va="center", ha="left", fontsize=FV, color=NAVY)
    ax.set_xlim(0, 34.1 * 1.32)
    ax.set_ylim(-0.5, n - 0.55)
    ax.set_xticks([]); ax.set_yticks([])
    bare(ax)
    header(fig, ax, n - 0.42, [(X_NAME, "Market", "left"), (X_CODE, "Product code", "left"),
                              (0.465, "Contract dollars, FY25", "left"), (X_HHI, "HHI", "right"),
                              (X_FIRM, "Largest firm and its share", "left")])
    title(fig, "The five largest civilian markets above HHI 2,500 in FY25")
    return {"appB_top5_markets": fig}


# ================================================================ B: the whole HHI range (as in v5)
def distribution():
    with matplotlib.rc_context():
        saved, sys.argv = sys.argv, [sys.argv[0], *([str(PILOT)] if PILOT else [])]
        rules = runpy.run_path(str(HERE / "make_report_figures.py"), run_name="rules_only")
        sys.argv = saved
    plt.rcParams.update(RC)
    my = pd.read_csv(INPUTS / "B-030" / "b030_market_years.csv", dtype={"agency": str, "market": str}, low_memory=False)
    pos = my[(my.hhi.notna()) & (my.market_net > 0) & (my.fiscal_year >= 2012)]
    data = [[y] + rules["weighted_quantiles"](g.hhi.values, g.market_net.values, [0.1, 0.25, 0.5, 0.75, 0.9])
            for y, g in pos.groupby("fiscal_year")]
    dist = pd.DataFrame(data, columns=["fy", "p10", "p25", "p50", "p75", "p90"])
    a, z = dist.iloc[0], dist.iloc[-1]
    for got, want in ((a.p50, 1695), (z.p50, 2863), (a.p25, 785), (z.p25, 1117), (a.p90, 9676), (z.p90, 9607)):
        close(got, want, 1, "Appendix B percentile")
    fig = plt.figure(figsize=(W, 2.75))
    ax = fig.add_axes([0.075, 0.12, 0.60, 0.70])
    ax.fill_between(dist.fy, dist.p10, dist.p90, color=XLNAVY, lw=0)
    ax.fill_between(dist.fy, dist.p25, dist.p75, color=LNAVY, lw=0)
    for col in ("p10", "p25", "p75", "p90"):
        ax.plot(dist.fy, dist[col], color="#8E9BB3", lw=0.6)
    ax.plot(dist.fy, dist.p50, color=NAVY, lw=1.8, marker="o", ms=3, zorder=3)
    ax.axhline(2500, color=ORANGE, lw=0.9, ls=(0, (4, 2)), zorder=2)
    ax.set_xlim(2011.7, 2025.3)
    ticks = list(range(2012, 2026, 2))
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"FY{str(y)[2:]}" for y in ticks])
    ax.set_ylim(0, 10000)
    ax.set_yticks([0, 2500, 5000, 7500, 10000])
    ax.set_yticklabels(["0", "2,500", "5,000", "7,500", "10,000"])
    ax.get_yticklabels()[1].set_color(ORANGE)
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    t = rowt(fig, ax)
    X_LAB, X_V12, X_V25 = 0.72, 0.875, 0.995
    labels = [("p90", "90th"), ("p75", "75th"), ("p50", "Median"), ("p25", "25th"), ("p10", "10th")]
    ypos = {"p90": z.p90, "p75": z.p75, "p50": z.p50 + 250, "p25": z.p25 + 380, "p10": z.p10 - 380}
    for col, name in labels:
        bold = "bold" if col == "p50" else "normal"
        fig.text(X_LAB, ypos[col], name, transform=t, va="center", ha="left", fontsize=FV, color=NAVY, weight=bold)
        fig.text(X_V12, ypos[col], f"{a[col]:,.0f}", transform=t, va="center", ha="right", fontsize=FV, color=NAVY, weight=bold)
        fig.text(X_V25, ypos[col], f"{z[col]:,.0f}", transform=t, va="center", ha="right", fontsize=FV, color=NAVY, weight=bold)
    fig.text(X_LAB, 10450, "Percentile", transform=t, va="bottom", ha="left", fontsize=FS, color=NAVY, weight="bold")
    for x, text in ((X_V12, "FY12"), (X_V25, "FY25")):
        fig.text(x, 10450, text, transform=t, va="bottom", ha="right", fontsize=FS, color=NAVY, weight="bold")
    ax.text(2011.85, 2650, "Highly concentrated above 2,500", fontsize=FS, color=ORANGE, va="bottom", ha="left")
    title(fig, "HHI of the market each civilian contract dollar went to, by percentile")
    return {"appB_hhi_distribution": fig}


# ================================================================ B: kind of purchase (as in v5)
def kinds():
    d = pd.read_csv(B027 / "b027_p9_defense_and_kinds.csv")
    d = d[d.table.str.startswith("civilian by kind") & d.fiscal_year.isin([2008, 2025]) & (d.group != "blank code")]
    order = [("services", "Services"), ("products", "Products"), ("construction", "Construction"), ("research", "Research")]
    printed = {"services": (32.3, 52.8, 84.5, 208.1), "products": (48.8, 51.8, 31.3, 52.1),
               "construction": (41.6, 58.9, 10.4, 20.5), "research": (79.5, 76.3, 14.9, 19.9)}
    rows = []
    for key, label in order:
        a = d[(d.group == key) & (d.fiscal_year == 2008)].iloc[0]
        z = d[(d.group == key) & (d.fiscal_year == 2025)].iloc[0]
        for got, want in ((a.share_above_2500_pct, printed[key][0]), (z.share_above_2500_pct, printed[key][1]),
                          (a.net / 1e9, printed[key][2]), (z.net / 1e9, printed[key][3])):
            close(got, want, 0.05, key)
        rows.append((label, a.share_above_2500_pct, z.share_above_2500_pct, a.net / 1e9, z.net / 1e9))
    rows.append(("All civilian", 41.6, 54.6, 141.1, 300.6))
    n = len(rows)
    fig = plt.figure(figsize=(W, 2.4))
    ax = fig.add_axes([0.19, 0.10, 0.53, 0.56])
    X_LAB, X_D = 0.0, 1.0
    t = rowt(fig, ax)
    ys = [n - 1 - i - (0.3 if r[0] == "All civilian" else 0) for i, r in enumerate(rows)]
    for y, (label, s08, s25, d08, d25) in zip(ys, rows):
        ax.annotate("", xy=(s25, y), xytext=(s08, y),
                    arrowprops=dict(arrowstyle="-|>", color=GRAYDOT, lw=1.2, shrinkA=4, shrinkB=4, mutation_scale=7))
        ax.scatter([s08], [y], s=30, facecolor="white", edgecolor=SLATE, linewidth=1.2, zorder=3)
        ax.scatter([s25], [y], s=34, color=ORANGE, zorder=3)
        up = s25 > s08
        ax.text((s08 - 1.6) if up else (s08 + 1.6), y, f"{s08:.1f}%", ha="right" if up else "left", va="center",
                fontsize=FV, color=SLATE)
        ax.text((s25 + 1.6) if up else (s25 - 1.6), y, f"{s25:.1f}%", ha="left" if up else "right", va="center",
                fontsize=FV, color=ORANGE, weight="bold")
        bold = "bold" if label == "All civilian" else "normal"
        fig.text(X_LAB, y, label, transform=t, va="center", ha="left", fontsize=FL, color=NAVY, weight=bold)
        fig.text(X_D, y, f"\\${d08:.1f}B to \\${d25:.1f}B", transform=t, va="center", ha="right", fontsize=FV, color=NAVY, weight=bold)
    fig.add_artist(Line2D([0.0, 1.0], [0.55, 0.55], transform=t, color=GRID, lw=0.8))
    ax.set_xlim(22, 88)
    ax.set_ylim(-0.75, n - 0.55)
    ax.set_xticks([30, 40, 50, 60, 70, 80])
    ax.set_xticklabels(["30%", "40%", "50%", "60%", "70%", "80%"])
    ax.set_yticks([])
    ax.xaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    bare(ax)
    header(fig, ax, n - 0.4, [(X_LAB, "Kind of purchase", "left"), (0.19, "Share of dollars in markets above 2,500", "left"),
                                (X_D, "Dollars before inflation, FY08 to FY25", "right")])
    fig.legend(handles=[Line2D([], [], marker="o", ls="", mfc="white", mec=SLATE, mew=1.2, ms=5.5, label="FY08"),
                        Line2D([], [], marker="o", ls="", color=ORANGE, ms=6, label="FY25")],
               loc="upper left", bbox_to_anchor=(0.0, 0.90), ncol=2, fontsize=FS, frameon=False,
               handletextpad=0.2, columnspacing=1.0, borderaxespad=0)
    title(fig, "Share of each kind’s civilian contract dollars in highly concentrated markets")
    return {"appB_kinds": fig}


# ================================================================ C: Energy's site contracts three ways
def energy():
    p6 = pd.read_csv(B027 / "b027_p6_doe_three_ways.csv")
    years = list(range(2008, 2026))
    series = [("Part 35 main", "Main measure", ORANGE, 1.6, 2.8),
              ("DOE's site contracts set aside", "Sites set aside", SLATE, 1.2, 2.3),
              ("DOE's site contracts as one market", "Sites as one market", GRAYDOT, 1.2, 2.3)]
    printed = {"Main measure": (41.6, 54.6, 3.4), "Sites set aside": (42.7, 53.9, 0.4),
               "Sites as one market": (37.9, 47.4, 0.1)}
    lines = []
    for key, label, colour, lw, ms in series:
        r = p6[p6.version.str.startswith(key)].iloc[0]
        vals = np.array([r[f"share_fy{y}_pct"] for y in years])
        ch = r["fy2012_2014_vs_fy2018_2020_change_points"]
        close(vals[0], printed[label][0], 0.05, label); close(vals[-1], printed[label][1], 0.05, label)
        close(ch, printed[label][2], 0.05, label)
        lines.append((label, colour, lw, ms, vals, ch))
    close(lines[0][4][4], 38.5, 0.05, "main measure FY12")  # Figure 2 and Table C1

    fig = plt.figure(figsize=(W, 2.6))
    ax = fig.add_axes([0.07, 0.12, 0.56, 0.68])
    ax.axvspan(2012.5, 2018.5, color="#E3E6EB", lw=0, zorder=0)
    ax.text(2015.5, 59.2, "Energy re-awards its weapons-site contracts, FY13 to FY18", ha="center", va="top",
            fontsize=FS, color=DGRAY)
    for label, colour, lw, ms, vals, _ in lines[::-1]:
        ax.plot(years, vals, color=colour, lw=lw, marker="o", ms=ms, zorder=3)
    ax.set_xlim(2007.5, 2025.5)
    ax.set_ylim(30, 60)
    ax.set_xticks([2008, 2012, 2016, 2020, 2024])
    ax.set_xticklabels(["FY08", "FY12", "FY16", "FY20", "FY24"])
    ax.set_yticks([30, 40, 50, 60])
    ax.set_yticklabels(["30%", "40%", "50%", "60%"])
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    t = rowt(fig, ax)
    X_LAB, X_CH, X_25 = 0.665, 0.905, 0.995
    ypos = {"Main measure": 56.6, "Sites set aside": 52.0, "Sites as one market": 47.4}
    for label, colour, lw, ms, vals, ch in lines:
        y = ypos[label]
        bold = "bold" if label == "Main measure" else "normal"
        fig.text(X_LAB, y, label, transform=t, va="center", ha="left", fontsize=FV, color=colour if colour != GRAYDOT else DGRAY, weight=bold)
        fig.text(X_CH, y, f"+{ch:.1f}", transform=t, va="center", ha="right", fontsize=FV, color=NAVY, weight=bold)
        fig.text(X_25, y, f"{vals[-1]:.1f}%", transform=t, va="center", ha="right", fontsize=FV, color=NAVY, weight=bold)
    fig.text(X_CH, 59.6, "Rise before\nFY20", transform=t, va="bottom", ha="right", fontsize=FS, color=NAVY, weight="bold",
             linespacing=1.05)
    fig.text(X_25, 59.6, "FY25", transform=t, va="bottom", ha="right", fontsize=FS, color=NAVY, weight="bold")
    title(fig, "Share of dollars in highly concentrated markets, three ways of counting Energy’s site contracts")
    return {"appF_energy": fig}


# ================================================================ D: the six paths
def paths():
    sh = pd.read_csv(B027 / "b027_shapes.csv")
    r = sh[sh.grouping == "all"].iloc[0]
    n = r.markets
    close(n, 6826, 0, "markets")
    keys = ["steady_rise", "one_step_up", "steady_fall", "one_step_down", "spike_and_return", "flat_or_other"]
    share = {k: 100 * r[f"{k}_markets"] / n for k in keys}
    dollars = {k: r[f"{k}_dollars_pct"] for k in keys}
    close(share["steady_rise"] + share["one_step_up"], 14.3, 0.05, "rose and held")
    close(share["steady_fall"] + share["one_step_down"], 5.1, 0.05, "fell and held")
    close(share["spike_and_return"], 50.3, 0.05, "jump"); close(share["flat_or_other"], 30.3, 0.05, "no pattern")
    close(dollars["flat_or_other"], 68, 0.5, "no pattern dollars")
    close(sum(share.values()), 100, 0.01, "paths add up")

    up = [1000, 1450, 1350, 1850, 1700, 2250, 2100, 2600, 2800]
    step = [1250, 1330, 1240, 1360, 3150, 3040, 3210, 3080, 3140]
    jump = [1500, 1620, 1540, 1580, 3350, 1640, 1560, 1660, 1600]
    none = [2050, 2350, 1900, 2300, 2050, 2450, 2100, 2250, 2000]
    shapes = {"steady_rise": up, "one_step_up": step, "steady_fall": up[::-1], "one_step_down": step[::-1],
              "spike_and_return": jump, "flat_or_other": none}
    # each made-up path must meet its own rule, and no earlier one, under the report's classify()
    with matplotlib.rc_context():
        saved, sys.argv = sys.argv, [sys.argv[0], *([str(PILOT)] if PILOT else [])]
        rules = runpy.run_path(str(HERE / "make_report_figures.py"), run_name="rules_only")
        sys.argv = saved
    plt.rcParams.update(RC)
    got = rules["classify"](np.array([shapes[k] for k in keys], dtype=float))
    names_in_code = ["steady rise", "one step up", "steady fall", "one step down", "spike and return", "flat or other"]
    assert list(got) == names_in_code, got

    info = {"steady_rise": (1, "Rose steadily", "Fitted slope of at least 100 points a year, a rise overall, and no single change more than half the rise"),
            "one_step_up": (2, "Rose in one step and held", "Rose at least 500 points, one change carried more than half of it, and later years stayed within 250 points of the new level"),
            "steady_fall": (3, "Fell steadily", "The mirror of path 1"),
            "one_step_down": (4, "Fell in one step and held", "The mirror of path 2"),
            "spike_and_return": (5, "One-year jump", "One year at least 1,000 points above both its FY12 to FY14 and its FY18 to FY20 averages"),
            "flat_or_other": (6, "No clear pattern", "Meets none of the five rules")}
    # Three rows of two, read in the order the rules are checked: rising paths, falling paths, then the rest.
    layout = [["steady_rise", "one_step_up"], ["steady_fall", "one_step_down"], ["spike_and_return", "flat_or_other"]]
    CW, RH, TOP = W / 2, 1.2, 0.36
    H = TOP + 3 * RH
    fig = plt.figure(figsize=(W, H))
    T = inches(fig)
    title(fig, "The six paths a market\u2019s HHI can take over FY12 to FY20, checked in this order")
    x = np.arange(9)
    AXW, AXH, TX = 1.28, 0.56, 1.66        # sketch width and height, and where the rule text starts, in inches
    for row, ks in enumerate(layout):
        for col, k in enumerate(ks):
            num, name, rule = info[k]
            x0, ytop = col * CW, H - TOP - row * RH
            fig.add_artist(Circle((x0 + 0.09, ytop - 0.12), 0.085, transform=T, facecolor=NAVY, edgecolor="none"))
            fig.text(x0 + 0.09, ytop - 0.125, str(num), transform=T, ha="center", va="center", fontsize=FS,
                     color="white", weight="bold")
            fig.text(x0 + 0.23, ytop - 0.12, name, transform=T, ha="left", va="center", fontsize=FL, color=NAVY,
                     weight="bold")
            ax = fig.add_axes([(x0 + 0.05) / W, (ytop - 0.3 - AXH) / H, AXW / W, AXH / H])
            y = np.array(shapes[k], float)
            ax.plot(x, y, color=NAVY, lw=1.3, marker="o", ms=2.4, zorder=3)
            if k in ("steady_rise", "steady_fall"):
                b = np.polyfit(x, y, 1)
                ax.plot(x, np.polyval(b, x), color=ORANGE, lw=1.0, ls=(0, (3, 2)), zorder=2)
            if k in ("one_step_up", "one_step_down"):
                j = int(np.argmax(np.abs(np.diff(y))))
                ax.plot([j, j + 1], y[j:j + 2], color=ORANGE, lw=2.0, zorder=4)
                lvl = y[j + 1]
                ax.fill_between([j + 1, 8], lvl - 250, lvl + 250, color=PORANGE, lw=0, zorder=1)
            if k == "spike_and_return":
                ax.scatter([4], [y[4]], s=22, color=ORANGE, zorder=5)
            ax.set_xlim(-0.4, 8.4)
            ax.set_ylim(600, 3700)
            ax.set_xticks([0, 8]); ax.set_xticklabels(["FY12", "FY20"])
            ax.set_yticks([])
            for side in ("top", "right", "left"):
                ax.spines[side].set_visible(False)
            ax.spines["bottom"].set_color(RULE)
            ax.tick_params(axis="x", length=0, pad=1.5, labelsize=7.5, labelcolor=DGRAY)
            fig.text(x0 + TX, ytop - 0.3, wrap(rule, 29), transform=T, ha="left", va="top",
                     fontsize=FS, color=NAVY, linespacing=1.12)
            fig.text(x0 + 0.05, ytop - 1.0, f"{share[k]:.1f}% of markets, {dollars[k]:.1f}% of dollars",
                     transform=T, ha="left", va="top", fontsize=FV,
                     color=NAVY, weight="bold")   # orange marks only the move each rule tests
    return {"appC_paths": fig}


# ================================================================ D: every chance check for question 2
def chance():
    mt = pd.read_csv(B027 / "b027_p3_market_test.csv")
    mt = mt[(mt.lines == 3784) & (mt.way_of_counting == "averaged")].set_index("method")
    rf = pd.read_csv(B027 / "b027_p3_rise_minus_fall.csv")
    rf = rf[rf.lines_built_on.str.contains("Part 35") & (rf.way_of_counting == "averaged") & (rf.unit == "dollars")
            & (rf.method == "plain shuffle")].iloc[0]
    pc = pd.read_csv(CHECKS / "path_chance_checks_v2.csv").set_index("check")
    assert (pc.draws == 20000).all()

    def m(method, what):
        r = mt.loc[method]
        return (r[f"{what}_observed_pct"], r[f"{what}_replicate_mean_pct"], r[f"{what}_p2_5_pct"],
                r[f"{what}_p97_5_pct"], r[f"{what}_p_value"])

    def pth(check, what):
        r = pc.loc[check]
        p = r["p_rose_held"] if what == "rose_held" else r["p_jump_as_few"]
        return (r[f"{what}_actual"], r[f"{what}_mean"], r[f"{what}_2.5pct"], r[f"{what}_97.5pct"], p)

    P, R, B3 = "plain shuffle (as in the report)", "rotation: random start year, wrapping around", "three-year blocks reordered"
    groups = [
        ("Rose or fell at least 500 points between the FY12 to FY14 and FY18 to FY20 averages, 3,784 markets", [
            ("Rose", "Years reordered", m("plain shuffle", "rising_by_count"), "More than chance", False),
            ("", "Start year rotated", m("rotation", "rising_by_count"), "More than chance", False),
            ("", "Sign of each change flipped", m("random-sign changes", "rising_by_count"), "Same as chance", True),
            ("Fell", "Years reordered", m("plain shuffle", "falling_by_count"), "Close to chance", True)]),
        ("Followed year by year over FY12 to FY20, 6,826 markets", [
            ("Rose and held", "Years reordered", pth(P, "rose_held"), "More than chance", False),
            ("", "Start year rotated", pth(R, "rose_held"), "More than chance", False),
            ("", "Three-year blocks reordered", pth(B3, "rose_held"), "More than chance", False),
            ("One-year jump", "Years reordered", pth(P, "jump"), "Fewer than chance", False),
            ("", "Start year rotated", pth(R, "jump"), "Fewer than chance", False),
            ("", "Three-year blocks reordered", pth(B3, "jump"), "Fewer than chance", False)])]
    gap = (rf.observed_gap_points, rf.replicate_mean_gap_points, rf.p2_5_points, rf.p97_5_points, rf.p_value_at_least_as_high)
    # the values the report prints (Appendix C)
    close(groups[0][1][0][2][0], 39.2, 0.05, "rose"); close(groups[0][1][0][2][1], 28.4, 0.05, "rose chance")
    close(groups[0][1][3][2][0], 29.4, 0.05, "fell"); close(groups[0][1][3][2][1], 28.4, 0.05, "fell chance")
    close(groups[0][1][1][2][4], 0.001, 0.0001, "rotation p"); close(groups[0][1][2][2][4], 0.61, 0.005, "sign p")
    close(groups[0][1][3][2][4], 0.10, 0.005, "fell p"); close(gap[0], 5.4, 0.05, "gap"); close(gap[4], 0.09, 0.005, "gap p")
    for (_, _, v, _, _), want in zip(groups[1][1], (8.9, 8.1, 9.4, 59.2, 57.4, 55.7)):
        close(v[1], want, 0.05, "path chance mean"); close(v[0], 14.3 if want < 20 else 50.3, 0.05, "path actual")
        close(v[4], 0.00005, 0.000001, "path p")

    def pfmt(p):
        return "0.00005" if p < 0.0001 else ("0.001" if p < 0.0015 else f"{p:.2f}")

    # One shared axis: how far each actual share sits from the average of its scrambled draws, in percentage
    # points. The chance band is centred near zero for every row, so each band is wide enough to see, and the
    # dollar-weighted gap (already in points) sits on the same axis.
    blocks = [("Rose at least 500 points between the FY12 to FY14 and FY18 to FY20 averages, 3,784 markets",
               [r[1:] for r in groups[0][1][:3]], "%"),
              ("Fell at least 500 points, same markets", [groups[0][1][3][1:]], "%"),
              ("Rose and held, followed year by year over FY12 to FY20, 6,826 markets", [r[1:] for r in groups[1][1][:3]], "%"),
              ("One-year jump, then fell back, same markets", [r[1:] for r in groups[1][1][3:]], "%"),
              ("Dollars in rising minus falling markets, 3,784 markets", [("Years reordered", gap, "Could be chance", True)], "pts")]
    ROW, GH, TOPH = 0.225, 0.27, 0.82
    nrows = sum(len(b[1]) for b in blocks)
    H = TOPH + len(blocks) * GH + nrows * ROW + 0.42
    fig = plt.figure(figsize=(W, H))
    title(fig, "Question 2’s results against chance: how far each actual share sits from the same years scrambled")
    X_SCR, X_ACT, X_CH, X0, X1, X_V, X_P = 0.0, 0.345, 0.425, 0.46, 0.77, 0.795, 1.0
    span = len(blocks) * GH / ROW + nrows
    ax = fig.add_axes([X0, 1 - (TOPH + span * ROW) / H, X1 - X0, span * ROW / H])
    t = rowt(fig, ax)
    ax.axvline(0, color=CHANCE_DARK, lw=1.0, zorder=3)
    y = span
    for bname, rows, unit in blocks:
        y -= GH / ROW
        fig.text(X_SCR, y + 0.42, bname, transform=t, ha="left", va="center", fontsize=FS, color=NAVY, weight="bold",
                 style="italic")
        for scr, (act, mean, lo, hi, pv), verdict, weak in rows:
            y -= 1
            yc = y + 0.5
            if weak:
                fig.add_artist(Rectangle((0.0, y + 0.06), 1.0, 0.88, transform=t, facecolor=PORANGE, edgecolor="none",
                                         zorder=-1))
            d, blo, bhi = act - mean, lo - mean, hi - mean
            ax.add_patch(Rectangle((blo, yc - 0.28), bhi - blo, 0.56, facecolor=LIGHT, edgecolor="none", zorder=2))
            ax.scatter([d], [yc], s=26, color=SLATE, zorder=4)
            sign = "+" if d >= 0 else "−"
            if d >= 0:
                ax.text(max(d, bhi) + 0.85, yc, f"{sign}{abs(d):.1f}", ha="left", va="center", fontsize=FS, color=NAVY, weight="bold")
            else:
                ax.text(min(d, blo) - 0.85, yc, f"{sign}{abs(d):.1f}", ha="right", va="center", fontsize=FS, color=NAVY, weight="bold")
            u = "%" if unit == "%" else ""
            fig.text(X_SCR + 0.02, yc, scr, transform=t, ha="left", va="center", fontsize=FV, color=NAVY)
            fig.text(X_ACT, yc, f"{act:.1f}{u}", transform=t, ha="right", va="center", fontsize=FV, color=NAVY)
            fig.text(X_CH, yc, f"{mean:.1f}{u}", transform=t, ha="right", va="center", fontsize=FV, color=CHANCE_DARK)
            fig.text(X_V, yc, verdict, transform=t, ha="left", va="center", fontsize=FS, color=NAVY)
            fig.text(X_P, yc, pfmt(pv), transform=t, ha="right", va="center", fontsize=FS, color=NAVY)
    ax.set_xlim(-11.5, 13.5)
    ax.set_ylim(0, span)
    ax.set_xticks([-10, -5, 0, 5, 10])
    ax.set_xticklabels(["−10", "−5", "0", "+5", "+10"])
    ax.set_yticks([])
    ax.xaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    bare(ax)
    ax.tick_params(axis="x", pad=1.5)
    ax.text(0.5, -0.32, "Actual minus chance, percentage points", transform=ax.transAxes, ha="center", va="top",
            fontsize=FS, color=DGRAY)
    header(fig, ax, span + 0.2, [(X_SCR, "How the years were scrambled", "left"), (X_ACT, "Actual", "right"),
                                 (X_CH, "Chance", "right"), (X0 + 0.01, "Distance from chance", "left"),
                                 (X_V, "Verdict", "left"), (X_P, "$p$", "right")])
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=SLATE, ms=5.2, label="Actual years"),
                        Patch(facecolor=LIGHT, label="Middle 95% of scrambled years"),
                        Line2D([], [], color=CHANCE_DARK, lw=1.0, label="Scrambled average"),
                        Patch(facecolor=PORANGE, label="Cannot rule out chance")],
               loc="upper left", bbox_to_anchor=(0.0, 1 - 0.27 / H), ncol=4, fontsize=FS, frameon=False,
               handlelength=1.1, handleheight=0.8, handletextpad=0.35, columnspacing=1.3, borderaxespad=0)
    return {"appC_chance": fig}


# ================================================================ E: question 3 models
def models():
    cv = pd.read_csv(RESULTS / "q3" / "q3_cv_scores.csv")
    pt = pd.read_csv(RESULTS / "q3" / "q3_permutation_tests.csv")
    pt = pt[pt.test == "labels shuffled"]
    order = [("starting HHI only, tree", "Tree on starting HHI alone", (0.53, 0.54)),
             ("all, logit", "Multinomial logistic regression, every feature", (0.51, 0.51)),
             ("all, tree depth 3", "Tree of depth 3, every feature", (0.55, 0.54)),
             ("all, random forest", "Random forest, every feature", (0.58, 0.57)),
             ("all but starting HHI, random forest", "Random forest without starting HHI", (0.52, 0.51))]
    lead, late = "lead FY12-14 vs FY18-20", "late FY21-22 vs FY24-25"
    rows = []
    for key, label, (p1, p2) in order:
        a = cv[(cv.pair == lead) & (cv.model == key)].bal_acc.iloc[0]
        b = cv[(cv.pair == late) & (cv.model == key)].bal_acc.iloc[0]
        close(a, p1, 0.005, label); close(b, p2, 0.005, label)
        q = pt[(pt.pair == lead) & (pt.model == key)]
        rows.append((label, a, b, None if q.empty else q.p.iloc[0], None if q.empty else q.null_max.iloc[0]))
    n = len(rows)
    fig = plt.figure(figsize=(W, 2.8))
    ax = fig.add_axes([0.43, 0.115, 0.42, 0.53])
    X_LAB, X_P = 0.0, 1.0
    t = rowt(fig, ax)
    ax.axvline(1 / 3, color=RULE, lw=0.9, ls=(0, (3, 2)), zorder=1)
    ax.text(1 / 3 + 0.004, -0.62, "Guessing scores 0.33", fontsize=FS, color=DGRAY, ha="left", va="center")
    for i, (label, a, b, p, nmax) in enumerate(rows):
        y = n - 1 - i
        if nmax is not None:
            ax.add_patch(Rectangle((1 / 3, y - 0.22), nmax - 1 / 3, 0.44, facecolor=LIGHT, edgecolor="none", zorder=2))
        ax.plot([1 / 3, max(a, b)], [y, y], color=GRID, lw=1.4, zorder=1)
        ax.scatter([b], [y], s=24, facecolor=PANEL, edgecolor=GRAYDOT, linewidth=1.1, zorder=3)
        ax.scatter([a], [y], s=30, color=SLATE, zorder=4)
        ax.text(max(a, b) + 0.007, y, f"{a:.2f}", ha="left", va="center", fontsize=FV, color=NAVY, weight="bold")
        fig.text(X_LAB, y, label, transform=t, va="center", ha="left", fontsize=FL, color=NAVY)
        ptxt = "not tested" if p is None else (f"{p:.2f}" if p >= 0.0095 else f"{p:.3f}")
        fig.text(X_P, y, ptxt, transform=t, va="center", ha="right", fontsize=FV, color=NAVY)
    ax.set_xlim(0.30, 0.62)
    ax.set_ylim(-0.95, n - 0.6)
    ax.set_xticks([0.35, 0.40, 0.45, 0.50, 0.55, 0.60])
    ax.set_yticks([])
    ax.xaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    bare(ax)
    header(fig, ax, n - 0.42, [(X_LAB, "Model", "left"), (0.43, "Balanced accuracy", "left"), (X_P, "Shuffled labels, $p$", "right")])
    leg = fig.legend(handles=[Line2D([], [], marker="o", ls="", color=SLATE, ms=5.5, label="FY12 to FY14, against FY18 to FY20"),
                              Line2D([], [], marker="o", ls="", mfc=PANEL, mec=GRAYDOT, mew=1.1, ms=5.0, label="FY21 to FY22, against FY24 to FY25")],
                     loc="upper left", bbox_to_anchor=(0.0, 1 - 0.27 / 2.8), ncol=2, fontsize=FS, frameon=False,
                     handlelength=1.1, handletextpad=0.3, columnspacing=1.4, borderaxespad=0)
    fig.legend(handles=[Patch(facecolor=LIGHT, label="The same model refit on shuffled labels, up to its highest score")],
               loc="upper left", bbox_to_anchor=(0.0, 1 - 0.45 / 2.8), ncol=1, fontsize=FS, frameon=False,
               handlelength=1.1, handleheight=0.8, handletextpad=0.3, borderaxespad=0)
    title(fig, "How well each question 3 model sorts markets into rising, falling and neither")
    return {"appD_models": fig}


# ================================================================ E: the next-year short list
def shortlist():
    ew = pd.read_csv(RESULTS / "pred" / "early_warning_scores.csv").set_index("model")
    every, alone = ew.loc["everything, boosted trees"], ew.loc["starting HHI only (boosted trees)"]
    close(every.top10pct_hit_rate, 0.74, 0.005, "top tenth"); close(every.base_rate, 0.30, 0.005, "base rate")
    close(every.share_of_crossings_caught_top10, 0.25, 0.005, "about a quarter")
    close(every.auc, 0.81, 0.005, "AUC every feature"); close(alone.auc, 0.75, 0.005, "AUC HHI alone")
    rows = [("All markets below 2,500", every.base_rate, 1.0, GRAYDOT, False),
            ("Top tenth by current HHI alone", alone.top10pct_hit_rate, alone.share_of_crossings_caught_top10, SLATE, False),
            ("Top tenth by the model with every feature", every.top10pct_hit_rate, every.share_of_crossings_caught_top10, ORANGE, True)]
    n = len(rows)
    fig = plt.figure(figsize=(W, 1.55))
    title(fig, "The next-year short list is accurate but far from complete, FY19 to FY24")
    ax1 = fig.add_axes([0.39, 0.05, 0.27, 0.58])
    ax2 = fig.add_axes([0.71, 0.05, 0.27, 0.58])
    t = rowt(fig, ax1)
    for i, (label, hit, caught, colour, bold) in enumerate(rows):
        y = n - 1 - i
        ax1.barh(y, 100, height=0.56, color="#E3E6EB", lw=0)
        ax1.barh(y, 100 * hit, height=0.56, color=colour, lw=0)
        ax1.text(100 * hit + 2, y, f"{100 * hit:.0f}%", va="center", ha="left", fontsize=FV, color=NAVY, weight="bold")
        ax2.barh(y, 100, height=0.56, color="#E3E6EB", lw=0)
        ax2.barh(y, 100 * caught, height=0.56, color=colour, lw=0)
        if caught < 0.99:
            ax2.text(100 * caught + 2, y, f"{100 * caught:.0f}%", va="center", ha="left", fontsize=FV, color=NAVY, weight="bold")
        else:
            ax2.text(50, y, "all of them", va="center", ha="center", fontsize=FS, color="white")
        fig.text(0.0, y, label, transform=t, va="center", ha="left", fontsize=FL, color=NAVY,
                 weight="bold" if bold else "normal")
    for a in (ax1, ax2):
        a.set_xlim(0, 100); a.set_ylim(-0.5, n - 0.5)
        a.set_xticks([]); a.set_yticks([])
        bare(a)
    header(fig, ax1, n - 0.35, [(0.0, "Markets below 2,500", "left"), (0.39, "Share that crossed 2,500 the next year", "left"),
                                (0.71, "Share of all next-year crossings", "left")])
    return {"appD_shortlist": fig}


# ================================================================ F: competition checks (v5, relabeled)
def competition():
    c = pd.read_csv(B027 / "b027_p8_competed.csv")
    c = c[c.label == "as recorded, before A-008's bid rules"]
    g = lambda fy, conc, col: c[(c.fiscal_year == fy) & (c.markets.str.startswith("above") == conc)][col].iloc[0]  # noqa: E731
    competed = ("FY25", g(2025, True, "competed_share_pct"), g(2025, False, "competed_share_pct"), (91.2, 88.3))
    one_offer = [("FY25", g(2025, True, "one_offer_share_of_all_net_pct"), g(2025, False, "one_offer_share_of_all_net_pct"), (10.1, 15.5)),
                 ("FY12", g(2012, True, "one_offer_share_of_all_net_pct"), g(2012, False, "one_offer_share_of_all_net_pct"), (12.6, 21.6))]
    for label, a, b, (pa, pb) in [competed, *one_offer]:
        close(a, pa, 0.05, label); close(b, pb, 0.05, label)
    growth = [("1.25 times", 26.3, 32.4), ("1.5 times", 22.1, 27.6), ("2 times", 17.3, 22.3), ("3 times", 11.9, 15.8)]
    ceiling = [("More than doubled", 8.1, 7.5)]  # from report_inputs/B-028/b028_growth.csv, recomputed by tools/check_growth_rows.py
    panels = [("Share of dollars competed", [competed[:3]], (0, 100), [0, 25, 50, 75, 100]),
              ("Share of all dollars that drew one offer", [r[:3] for r in one_offer], (0, 25), [0, 5, 10, 15, 20, 25]),
              ("Awards of \\$1 million or more signed FY12 to FY20: spending passed the first obligation by",
               growth, (0, 35), [0, 10, 20, 30]),
              ("The same awards: their ceiling", ceiling, (0, 35), [0, 10, 20, 30])]
    ROW, NAME, AXIS, GAP, TOP = 0.25, 0.27, 0.22, 0.12, 0.62
    H = TOP + sum(NAME + ROW * len(r) + AXIS + GAP for _, r, _, _ in panels) - GAP
    fig = plt.figure(figsize=(W, H))
    title(fig, "Concentrated markets against less concentrated markets")
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=ORANGE, ms=6, label="Concentrated (HHI above 2,500)"),
                        Line2D([], [], marker="o", ls="", color=GRAYDOT, ms=5.6, label="Less concentrated")],
               loc="upper left", bbox_to_anchor=(0.0, 1 - 0.3 / H), ncol=2, fontsize=FS, frameon=False,
               handletextpad=0.2, columnspacing=1.4, borderaxespad=0)
    y = H - TOP
    for name, rows, xlim, ticks in panels:
        fig.text(0.0, (y - 0.06) / H, name, ha="left", va="top", fontsize=FL, color=NAVY, weight="bold")
        y -= NAME
        h = ROW * len(rows)
        ax = fig.add_axes([0.42, (y - h) / H, 0.52, h / H])
        t = rowt(fig, ax)
        for i, (label, a, b) in enumerate(rows):
            yy = len(rows) - 1 - i
            fig.text(0.02, yy, label, transform=t, ha="left", va="center", fontsize=FL, color=NAVY)
            ax.plot([a, b], [yy, yy], color=MGRAY_LINE, lw=1.4, zorder=1)
            ax.scatter([b], [yy], s=30, color=GRAYDOT, zorder=3)
            ax.scatter([a], [yy], s=34, color=ORANGE, zorder=4)
            span = xlim[1] - xlim[0]
            lo_is_a = a <= b
            ax.text(min(a, b) - 0.02 * span, yy, f"{(a if lo_is_a else b):.1f}%", ha="right", va="center", fontsize=FV,
                    color=ORANGE if lo_is_a else DGRAY, weight="bold" if lo_is_a else "normal")
            ax.text(max(a, b) + 0.02 * span, yy, f"{(b if lo_is_a else a):.1f}%", ha="left", va="center", fontsize=FV,
                    color=DGRAY if lo_is_a else ORANGE, weight="normal" if lo_is_a else "bold")
        ax.set_xlim(*xlim)
        ax.set_ylim(-0.5, len(rows) - 0.5)
        ax.set_xticks(ticks)
        ax.set_xticklabels([f"{v}%" for v in ticks])
        ax.set_yticks([])
        ax.xaxis.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        bare(ax)
        ax.tick_params(axis="x", pad=1.5)
        y -= h + AXIS + GAP
    return {"appE_competition": fig}


# ================================================================ G: the VA's outside care
def va():
    d = pd.read_csv(B027 / "b027_p4_va.csv")
    d = d[d.market == "VA outside care (Q201, G007, Q999 as one market)"].sort_values("fiscal_year")
    chk = pd.read_csv(CHECKS / "va_outside_care_hhi_by_year.csv").set_index("fiscal_year")
    for _, r in d.iterrows():
        close(r.hhi, chk.loc[r.fiscal_year, "hhi_market_table"], 0.06, f"VA HHI {r.fiscal_year}")
    hh = d.set_index("fiscal_year").hhi
    close(hh[2015], 776, 0.5, "FY15"); close(hh[2016], 2637, 0.5, "FY16"); close(hh[2025], 5181, 0.6, "FY25")
    assert (hh.loc[2016:] > 2500).all() and (hh.loc[:2015] < 2500).all()
    assert d.set_index("fiscal_year").top1_family[2021].upper().startswith("OPTUM")
    optum, triwest, optum_rate = 783.4, 127.3, 648.7  # VA OIG (2025) as the report prints them
    close(optum + triwest, 910.7, 0.05, "dental total")

    H = 3.42
    fig = plt.figure(figsize=(W, H))
    title(fig, "HHI of the VA’s outside-care market (Q201, G007 and Q999 as one market), FY12 to FY25")
    ax = fig.add_axes([0.085, 1 - 2.35 / H, 0.68, 1.85 / H])
    ax.axhline(2500, color=ORANGE, lw=0.9, ls=(0, (4, 2)), zorder=1)
    ax.text(2025.4, 2380, "Highly concentrated above 2,500", color=ORANGE, fontsize=FS, ha="right", va="top", zorder=5)
    a0, a1 = 2019.5, 2023.5 + 7.5 / 12
    ax.add_patch(Rectangle((a0, 0), a1 - a0, 7000, facecolor="#DCE3EE", lw=0, zorder=0.5))
    ax.text((a0 + a1) / 2, 300, "Years the dental audit\ncovers, FY20 to May 2024", ha="center", va="bottom",
            fontsize=FS, color=NAVY, linespacing=1.05, zorder=5)
    ax.plot(hh.index, hh.values, color=NAVY, lw=1.6, marker="o", ms=3, zorder=4)
    for fy, dx, dy, ha, va_ in ((2015, -0.15, 220, "right", "bottom"), (2016, 0.2, -380, "left", "top"),
                                (2025, 0, 260, "center", "bottom")):
        ax.text(fy + dx, hh[fy] + dy, f"{int(hh[fy] + 0.5):,}", ha=ha, va=va_, fontsize=FV, color=NAVY, weight="bold")
    events = [(2016, "FY16: Veterans Choice\nmoney enters the records"), (2018 + 8.5 / 12 - 0.5, "June 2018:\nMISSION Act"),
              (2021, "FY21: Optum becomes\nthe largest firm")]
    for x, text in events:
        ax.plot([x, x], [6250, 6600], color=SLATE, lw=0.8, zorder=3)
    ax.text(2016, 6250, events[0][1], ha="right", va="top", fontsize=7.5, color=SLATE, linespacing=1.05)
    ax.text(events[1][0] - 0.1, 6250, events[1][1], ha="right", va="top", fontsize=7.5, color=SLATE, linespacing=1.05)
    ax.text(2021.1, 6600, events[2][1], ha="left", va="top", fontsize=7.5, color=SLATE, linespacing=1.05)
    ax.set_xlim(2011.5, 2025.5)
    ax.set_ylim(0, 7000)
    ax.set_xticks([2012, 2014, 2016, 2018, 2020, 2022, 2024])
    ax.set_xticklabels([f"FY{str(y)[2:]}" for y in (2012, 2014, 2016, 2018, 2020, 2022, 2024)])
    ax.set_yticks([0, 2500, 5000])
    ax.set_yticklabels(["0", "2,500", "5,000"])
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    # what an even split would score, at the right edge
    t = rowt(fig, ax)
    for yv, text in ((5000, "Two firms with\nequal shares: 5,000"), (2500, "Four firms with\nequal shares: 2,500")):
        fig.add_artist(Line2D([0.775, 0.80], [yv, yv], transform=t, color=SLATE, lw=0.9))
        fig.text(0.81, yv, text, transform=t, ha="left", va="center", fontsize=FS, color=SLATE, linespacing=1.05)
    # the dental overpayment, split
    fig.text(0.0, 1 - 2.72 / H, "What the VA paid the two firms above what they paid dentists, FY20 to May 2024: \\$910.7 million",
             fontsize=FL, color=NAVY, weight="bold", va="top")
    axb = fig.add_axes([0.0, 1 - 3.32 / H, 1.0, 0.36 / H])
    left = 0
    parts = [(optum_rate, ORANGE, "Optum, from a mistaken rise in its dental rates\n\\$648.7 million", "white"),
             (optum - optum_rate, SLATE, "Optum, other\n\\$134.7 million", "white"),
             (triwest, GRAYDOT, "TriWest\n\\$127.3 million", NAVY)]
    for v, colour, text, ink in parts:
        axb.barh(0, v, left=left, height=1.0, color=colour, lw=0.8, edgecolor=PANEL)
        axb.text(left + v / 2, 0, text, ha="center", va="center", fontsize=FS, color=ink, linespacing=1.05)
        left += v
    axb.set_xlim(0, 910.7)
    axb.set_ylim(-0.5, 0.5)
    axb.set_xticks([]); axb.set_yticks([])
    bare(axb)
    return {"appG_va": fig}


def draw_all():
    plt.rcParams.update(RC)
    figs = {}
    for f in (pipeline, change):
        figs.update(f())
    figs.pop("_parts", None)
    figs.update(top5())
    figs.update(distribution())
    plt.rcParams.update(RC)
    for f in (kinds, energy, paths):
        figs.update(f())
    plt.rcParams.update(RC)
    for f in (chance, models, shortlist, competition, va):
        figs.update(f())
    return figs


def save(figs):
    OUT.mkdir(exist_ok=True)
    for name, fig in figs.items():
        fig.savefig(OUT / f"{name}.pdf", metadata={"CreationDate": None}, **SAVE)
        fig.savefig(OUT / f"{name}.png", dpi=200, **SAVE)
        plt.close(fig)


if __name__ == "__main__":
    save(draw_all())
    print("wrote", sorted(p.name for p in OUT.glob("app*")))
