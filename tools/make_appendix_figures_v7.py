"""Make the appendix figures of the final report (figures_v7) in the grammar of Figures 1 to 4.

Every chart is drawn the way make_figure2_v5.py, make_figure3_v5.py and make_figure4_v5.py draw theirs:
3.25 inches wide (the report's column width), FreeSerif (the body's Times), title in 8-point bold navy saying
what is measured and of what base, category labels as tick labels at 8 points, values at the bar or line ends
at 7.5 points, no value axis on bar charts, legends as in Figures 2 to 4, and the shared pale panel.
  * against chance -> Figure 4: slate bar for the actual years, light-blue bar for the years scrambled
  * over the years  -> Figure 2: orange line with points for the main series, gray for the comparison
  * parts of a whole -> Figure 3: stacked bars, orange first
  * concentrated against less concentrated -> Figure 4's pairs, orange against gray
The two schematics (appA_pipeline, appC_paths) keep Figure 1's form at the full text width.
Every value is checked against its source file, or against the number the report prints, before it is drawn.

Run from the repo:  python tools/make_appendix_figures_v7.py
Reads report_inputs/ and checks/. Optional arguments: a fy2025-pilot folder, a results folder
(holding q3/ and pred/) and an output folder.
"""
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

for _f in sorted(Path("/usr/share/fonts/truetype/freefont").glob("FreeSerif*.ttf")):
    font_manager.fontManager.addfont(str(_f))

HERE = Path(__file__).resolve().parent
PILOT = Path(sys.argv[1]) if len(sys.argv) > 1 else None  # optional: a fy2025-pilot folder to read from instead
INPUTS = PILOT / ".tmp" if PILOT else HERE.parent / "report_inputs"  # the result tables
RESULTS = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "report_inputs"
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else HERE.parent / "figures_v7"
B027 = INPUTS / "B-027"
CHECKS = HERE.parent / "checks"

# Figures 2 to 4's colours, under their names
NAVY, ACTUAL, CHANCE, CHANCE_TEXT, ORANGE, BAND = "#1F2A44", "#46597A", "#A9C6E6", "#3B6EA5", "#C8501E", "#FBEBDF"
BLUEGRAY, MGRAY, GRID, DGRAY, LIGHTGRAY, PANEL = "#8C93A3", "#BDBDBD", "#E6E8EC", "#555555", "#D6DAE1", "#F1F3F6"
RC = {"font.family": "FreeSerif", "mathtext.fontset": "custom", "mathtext.rm": "FreeSerif",
      "mathtext.it": "FreeSerif:italic", "mathtext.bf": "FreeSerif:bold", "pdf.fonttype": 42,
      "font.size": 9, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 8,
      "axes.linewidth": 0.6, "xtick.major.width": 0.6, "xtick.direction": "out",
      "savefig.bbox": "standard", "figure.facecolor": PANEL, "savefig.facecolor": PANEL, "axes.facecolor": PANEL}
CW = 3.25


def close(a, b, tol, what):
    assert abs(a - b) <= tol, (what, a, b)


def title(fig, text):
    fig.text(0.02, 0.985, text, fontsize=8, color=NAVY, weight="bold", ha="left", va="top", linespacing=1.15)


def bar_axes(ax, n, xmax):
    """Figure 4's bar frame: labels at left, a thin left spine, no value axis."""
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xticks([])
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_linewidth(0.6)
    ax.tick_params(axis="y", length=0, pad=4)


def legend_top(fig, handles, y, ncol=2):
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.02, y), ncol=ncol, fontsize=7.5, frameon=False,
               handlelength=1.1, handleheight=0.9, handletextpad=0.4, columnspacing=1.2, borderaxespad=0)


def boxed_legend(ax, handles):
    lg = ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=1, fontsize=7, frameon=True,
                   facecolor=PANEL, edgecolor="none", framealpha=1.0, borderpad=0.25, handlelength=1.5,
                   handletextpad=0.4, labelspacing=0.25, borderaxespad=0.15)
    lg.set_zorder(5)


# text versions of the series colours, 4.5:1 or more on the panel and on the bands; marks keep the series colours
TEXT_GRAY, TEXT_CHANCE, TEXT_ORANGE = "#636873", "#396AA0", "#B0461A"
ZEBRA = "#E4E7EC"  # one step darker than the panel, for alternating row bands


def bands(ax, spans):
    """Alternating row bands behind grouped bars, across the labels too, like the shaded rows of the tables."""
    from matplotlib.patches import Rectangle
    from matplotlib.transforms import blended_transform_factory
    tr = blended_transform_factory(ax.figure.transFigure, ax.transData)
    for lo, hi in spans:
        ax.add_patch(Rectangle((0.0, lo), 1.0, hi - lo, transform=tr, facecolor=ZEBRA, edgecolor="none",
                               zorder=0, clip_on=False))


def year_axis(ax, lo, hi, ticks):
    ax.set_xlim(lo, hi)
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"'{str(y)[2:]}" for y in ticks])
    ax.set_xlabel("Fiscal year", labelpad=2)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


# ================================================================ B: where the gain came from, by market
def change_by_market():
    tm = pd.read_csv(B027 / "b027_top_markets.csv", dtype={"agency": str})
    cs = pd.read_csv(B027 / "b027_change_summary.csv")
    full = "FY2012 to FY2014 against FY2023 to FY2025"
    names = {"VA outside care": "VA outside care", "M199": "Energy site management", "Q403": "VA medical screening",
             "Y1PZ": "Homeland Security construction", "R499": "Energy professional support"}
    top = tm[tm.windows == full].sort_values("rank").head(5)
    s = cs[(cs.windows == full) & (cs.ranking == "whole change")].iloc[0]
    rows = [(names[r.market], r.whole_change_points, ORANGE if r.market == "VA outside care" else ACTUAL) for _, r in top.iterrows()]
    close(rows[0][1], 9.7, 0.05, "VA"); close(s.top_5_points, 17.3, 0.05, "five"); close(s.outside_top_5_points, -4.5, 0.05, "others")
    close(s.total_points, 12.7, 0.05, "whole"); close(sum(r[1] for r in rows) + s.outside_top_5_points, s.total_points, 0.01, "adds up")
    rows += [("All other markets", s.outside_top_5_points, BLUEGRAY), ("Whole change", s.total_points, NAVY)]

    fig = plt.figure(figsize=(CW, 2.45))
    ax = fig.add_axes([0.47, 0.02, 0.51, 0.70])
    n, run = len(rows), 0.0
    for i, (name, v, colour) in enumerate(rows):
        y = n - 1 - i
        if name == "Whole change":
            lo, hi = 0.0, v
        else:
            lo, hi = min(run, run + v), max(run, run + v)
            run += v
        ax.barh(y, hi - lo, left=lo, height=0.62, color=colour)
        txt = f"{v:.1f}" if name == "Whole change" else f"{v:+.1f}".replace("-", "−")
        ax.text(hi + 0.3, y, txt, va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1])
    for t in ax.get_yticklabels():
        if t.get_text() in ("VA outside care", "Whole change"):
            t.set_fontweight("bold")
    bar_axes(ax, n, 20.5)
    title(fig, "Change in the share of civilian contract dollars\nin highly concentrated markets, FY12 to FY14\n"
               "against FY23 to FY25 (cents of every dollar)")
    return {"appB_change_market": fig}


# ================================================================ B: where the gain came from, by kind of change
def change_by_kind():
    p6 = pd.read_csv(B027 / "b027_p6_doe_three_ways.csv")
    cs = pd.read_csv(B027 / "b027_change_summary.csv")
    main = p6[p6.version.str.startswith("Part 35 main")].iloc[0]
    pairs = [("FY12 to FY14,\nthen FY18 to FY20", "fy2012_2014_vs_fy2018_2020", (3.4, 0.4, 2.4, 0.6)),
             ("FY18 to FY20,\nthen FY23 to FY25", None, (9.3, 5.1, 2.4, 1.8)),
             ("FY12 to FY14,\nthen FY23 to FY25", "fy2012_2014_vs_fy2023_2025", (12.7, 3.2, 8.4, 1.2))]
    parts = []
    for label, key, printed in pairs:
        if key:
            v = (main[f"{key}_change_points"], main[f"{key}_money_moving"], main[f"{key}_markets_changing"],
                 main[f"{key}_markets_appearing_or_ending"])
        else:
            w = cs[cs.windows == "FY2018 to FY2020 against FY2023 to FY2025"].set_index("ranking").total_points
            v = (w["whole change"], w["money moving"], w["markets changing"], w["markets appearing or ending"])
        for got, want in zip(v, printed):
            close(got, want, 0.05, label)
        parts.append((label, *v))
    fig = plt.figure(figsize=(CW, 2.45))
    ax = fig.add_axes([0.30, 0.02, 0.68, 0.60])
    # label ink on each segment: navy on gray-blue is 4.6:1 contrast, where white was 3.1:1
    kinds = [("Markets crossing 2,500", ORANGE, "white"), ("Money moving", BLUEGRAY, NAVY),
             ("Markets that began or ended", LIGHTGRAY, NAVY)]
    n = len(parts)
    for i, (label, whole, money, crossing, began) in enumerate(parts):
        y = n - 1 - i
        left = 0.0
        small = []
        for (kname, colour, ink), v in zip(kinds, (crossing, money, began)):
            ax.barh(y, v, left=left, height=0.55, color=colour, edgecolor=PANEL, lw=0.6)
            if v >= 1.0:
                ax.text(left + v / 2, y, f"{v:.1f}", ha="center", va="center", fontsize=7, color=ink)
            else:
                small.append(f"{v:.1f}")
            left += v
        ax.text(whole + 0.3, y, f"{whole:.1f}", va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
        if small:
            ax.text(whole + 1.4, y, "(" + " and ".join(small) + ")", va="center", ha="left", fontsize=7, color=DGRAY)
    ax.set_yticks(range(n))
    ax.set_yticklabels([p[0] for p in parts][::-1], linespacing=0.95)
    bar_axes(ax, n, 15.5)
    title(fig, "Change in the share of civilian contract dollars\nin highly concentrated markets, by kind of change\n"
               "(cents of every dollar)")
    legend_top(fig, [Patch(facecolor=c, label=k) for k, c, _ in kinds], 1 - 0.56 / 2.45, ncol=2)
    return {"appB_change_kind": fig}


# ================================================================ B: five largest markets
def top5():
    d = pd.read_csv(B027 / "b027_p4_largest_concentrated_markets.csv", dtype={"agency": str})
    d = d[d.fiscal_year == 2025].sort_values("rank")
    names = {"VA outside care": ("VA outside care", "Optum"), "M199": ("Energy site management", "Honeywell"),
             "6505": ("VA drugs", "McKesson"), "Q403": ("VA medical screening", "Leidos"),
             "Y1PZ": ("Homeland Security\nconstruction", "BCCG joint venture")}
    printed = {"VA outside care": (34.1, 65.9), "M199": (18.4, 42.2), "6505": (11.7, 98.0), "Q403": (8.1, 34.4), "Y1PZ": (5.1, 60.9)}
    rows = []
    for _, r in d.iterrows():
        close(r.dollars / 1e9, printed[r.market][0], 0.05, r.market); close(r.top_family_share_pct, printed[r.market][1], 0.05, r.market)
        name, firm = names[r.market]
        rows.append((name, firm, r.dollars / 1e9, int(r.hhi + 0.5), r.top_family_share_pct, r.agency == "036"))
    close(sum(r[2] for r in rows), 77.4, 0.05, "five total")
    fig = plt.figure(figsize=(CW, 2.45))
    ax = fig.add_axes([0.36, 0.02, 0.62, 0.70])
    n = len(rows)
    for i, (name, firm, usd, hhi, share, va) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y, usd, height=0.6, color=ORANGE if va else ACTUAL)
        ax.text(usd + 0.6, y + 0.13, f"\\${usd:.1f}B, HHI {hhi:,}", va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
        ax.text(usd + 0.6, y - 0.2, f"{firm} {share:.0f}%", va="center", ha="left", fontsize=7, color=DGRAY)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], linespacing=0.95)
    for t, r in zip(ax.get_yticklabels()[::-1], rows):
        if r[5]:
            t.set_color(ORANGE)
    bar_axes(ax, n, 60)
    title(fig, "The five largest highly concentrated civilian\nmarkets in FY25 (contract dollars, the market's\n"
               "HHI, and its largest firm's share)")
    return {"appB_top5_markets": fig}


# ================================================================ B: the whole HHI range, Figure 2's form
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
        close(got, want, 1, "percentile")
    fig = plt.figure(figsize=(CW, 2.45))
    ax = fig.add_axes([0.14, 0.165, 0.71, 0.63])
    ax.fill_between(dist.fy, dist.p10, dist.p90, color="#DADDE3", lw=0, zorder=1)
    ax.fill_between(dist.fy, dist.p25, dist.p75, color="#C3C8D1", lw=0, zorder=1)
    ax.axhline(2500, color=MGRAY, lw=0.8, ls=(0, (3, 2)), zorder=2)
    ax.plot(dist.fy, dist.p50, color=ORANGE, lw=1.6, marker="o", ms=2.8, zorder=3)
    ax.text(2012.25, a.p50 - 260, f"{a.p50:,.0f}", color=ORANGE, fontsize=8, ha="left", va="top", weight="bold")
    ax.text(2025.6, z.p50, f"{z.p50:,.0f}", color=ORANGE, fontsize=8, ha="left", va="center", weight="bold", clip_on=False)
    for col, name in (("p25", "25th"), ("p75", "75th"), ("p90", "90th")):
        ax.text(2025.6, z[col], f"{z[col]:,.0f}\n{name}", color=DGRAY, fontsize=7, ha="left", va="center", clip_on=False,
                linespacing=0.95)
    ax.text(2016.5, 2580, "2,500", color=DGRAY, fontsize=7, ha="center", va="bottom")
    year_axis(ax, 2011.5, 2025.5, [2012, 2014, 2016, 2018, 2020, 2022, 2024])
    ax.set_ylim(0, 10000)
    ax.set_yticks([0, 2500, 5000, 7500, 10000])
    ax.set_yticklabels(["0", "2,500", "5,000", "7,500", "10,000"])
    title(fig, "HHI of the market each civilian contract dollar\nwent to (dollar-weighted percentiles)")
    boxed_legend(ax, [Line2D([], [], color=ORANGE, lw=1.6, marker="o", ms=2.8, label="Median"),
                      Patch(facecolor="#C3C8D1", label="25th to 75th percentile"),
                      Patch(facecolor="#DADDE3", label="10th to 90th percentile")])
    return {"appB_hhi_distribution": fig}


# ================================================================ B: kinds of purchase, Figure 4's pairs
def kinds():
    d = pd.read_csv(B027 / "b027_p9_defense_and_kinds.csv")
    d = d[d.table.str.startswith("civilian by kind") & d.fiscal_year.isin([2008, 2025]) & (d.group != "blank code")]
    order = [("services", "Services"), ("products", "Products"), ("construction", "Construction"), ("research", "Research")]
    printed = {"services": (32.3, 52.8), "products": (48.8, 51.8), "construction": (41.6, 58.9), "research": (79.5, 76.3)}
    rows = []
    for key, label in order:
        a = d[(d.group == key) & (d.fiscal_year == 2008)].iloc[0]
        z = d[(d.group == key) & (d.fiscal_year == 2025)].iloc[0]
        close(a.share_above_2500_pct, printed[key][0], 0.05, key); close(z.share_above_2500_pct, printed[key][1], 0.05, key)
        rows.append((label, a.share_above_2500_pct, z.share_above_2500_pct))
    rows.append(("All civilian", 41.6, 54.6))  # Figure 2's FY08 and FY25 values
    fig = plt.figure(figsize=(CW, 2.45))
    ax = fig.add_axes([0.27, 0.01, 0.71, 0.68])
    n = len(rows)
    for i, (label, s08, s25) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y + 0.19, s08, height=0.36, color=BLUEGRAY)
        ax.text(s08 + 1.0, y + 0.19, f"{s08:.1f}%", va="center", ha="left", fontsize=7.5, color=DGRAY)
        ax.barh(y - 0.19, s25, height=0.36, color=ORANGE)
        ax.text(s25 + 1.0, y - 0.19, f"{s25:.1f}%", va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1])
    ax.get_yticklabels()[0].set_fontweight("bold")
    bar_axes(ax, n, 92)
    title(fig, "% of each kind's civilian contract dollars in highly\nconcentrated markets (HHI above 2,500)")
    legend_top(fig, [Patch(facecolor=BLUEGRAY, label="FY08"), Patch(facecolor=ORANGE, label="FY25")], 1 - 0.43 / 2.45)
    return {"appB_kinds": fig}


# ================================================================ B: the share at each cutoff (the deck's slide 8, in Figure 4's pairs)
def cutoffs():
    c = pd.read_csv(B027 / "b027_p5_cutoffs.csv")
    c = c[c.scope.str.startswith("Part 35 main")].set_index("fiscal_year")
    close(c.loc[2008, "share_above_2500_pct"], 41.6, 0.05, "FY08 at 2,500"); close(c.loc[2025, "share_above_2500_pct"], 54.6, 0.05, "FY25 at 2,500")
    rows = [("1,800", 1800), ("2,000", 2000), ("2,500, our cutoff", 2500), ("3,000", 3000)]
    fig = plt.figure(figsize=(CW, 2.2))
    ax = fig.add_axes([0.27, 0.01, 0.71, 0.66])
    n = len(rows)
    for i, (label, k) in enumerate(rows):
        y = n - 1 - i
        a, z = c.loc[2008, f"share_above_{k}_pct"], c.loc[2025, f"share_above_{k}_pct"]
        ax.barh(y + 0.19, a, height=0.36, color=BLUEGRAY)
        ax.text(a + 1.0, y + 0.19, f"{a:.1f}%", va="center", ha="left", fontsize=7.5, color=DGRAY)
        ax.barh(y - 0.19, z, height=0.36, color=ORANGE)
        ax.text(z + 1.0, y - 0.19, f"{z:.1f}%", va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1])
    ax.get_yticklabels()[1].set_fontweight("bold")
    bar_axes(ax, n, 80)
    title(fig, "% of civilian contract dollars in markets above\neach HHI cutoff")
    legend_top(fig, [Patch(facecolor=BLUEGRAY, label="FY08"), Patch(facecolor=ORANGE, label="FY25")], 1 - 0.43 / 2.2)
    return {"appB_cutoffs": fig}


# ================================================================ C: every chance check, Figure 4's form
def chance():
    mt = pd.read_csv(B027 / "b027_p3_market_test.csv")
    mt = mt[(mt.lines == 3784) & (mt.way_of_counting == "averaged")].set_index("method")
    pc = pd.read_csv(CHECKS / "path_chance_checks_v2.csv").set_index("check")
    assert (pc.draws == 20000).all()
    P, R, B3 = "plain shuffle (as in the report)", "rotation: random start year, wrapping around", "three-year blocks reordered"

    def m(method, what):
        r = mt.loc[method]
        return r[f"{what}_observed_pct"], r[f"{what}_replicate_mean_pct"], r[f"{what}_p_value"]

    def pth(check, what):
        r = pc.loc[check]
        return r[f"{what}_actual"], r[f"{what}_mean"], r["p_rose_held"] if what == "rose_held" else r["p_jump_as_few"]

    groups = [("Rose 500 points", [("years reordered", m("plain shuffle", "rising_by_count"), None),
                                   ("start year rotated", m("rotation", "rising_by_count"), None),
                                   ("direction of changes flipped", m("random-sign changes", "rising_by_count"), "same as chance")]),
              ("Fell 500 points", [("years reordered", m("plain shuffle", "falling_by_count"), "close to chance")]),
              ("Rose and held", [("years reordered", pth(P, "rose_held"), None), ("start year rotated", pth(R, "rose_held"), None),
                                 ("three-year blocks reordered", pth(B3, "rose_held"), None)]),
              ("One-year jump", [("years reordered", pth(P, "jump"), None), ("start year rotated", pth(R, "jump"), None),
                                 ("three-year blocks reordered", pth(B3, "jump"), None)])]
    # the numbers the report prints
    checks = {("Rose 500 points", 0): (39.2, 28.4, 0.001), ("Rose 500 points", 1): (39.2, 30.7, 0.001),
              ("Rose 500 points", 2): (39.2, 39.4, 0.61), ("Fell 500 points", 0): (29.4, 28.4, 0.10),
              ("Rose and held", 0): (14.3, 8.9, 0.00005), ("Rose and held", 1): (14.3, 8.1, 0.00005), ("Rose and held", 2): (14.3, 9.4, 0.00005),
              ("One-year jump", 0): (50.3, 59.2, 0.00005), ("One-year jump", 1): (50.3, 57.4, 0.00005), ("One-year jump", 2): (50.3, 55.7, 0.00005)}
    for g, rows in groups:
        for k, (_, (act, mean, p), _) in enumerate(rows):
            want = checks[(g, k)]
            close(act, want[0], 0.05, g); close(mean, want[1], 0.05, g); close(p, want[2], 0.005 if want[2] > 0.01 else 0.0001, g)

    def pfmt(p):
        return "0.00005" if p < 0.0001 else ("0.001" if p < 0.0015 else f"{p:.2f}")

    labels, bars = [], []
    for g, rows in groups:
        labels.append(g)
        bars.append(("actual", rows[0][1][0], None, None))
        for scr, (act, mean, p), note in rows:
            labels.append(scr)
            bars.append(("chance", mean, p, note))
    n = len(bars)
    H = 0.62 + n * 0.17 + 0.05
    fig = plt.figure(figsize=(CW, H))
    ax = fig.add_axes([0.40, 0.03 / H, 0.58, n * 0.17 / H])
    start = 0  # band the second and fourth groups (Fell 500 points, One-year jump)
    for k, (g, rows) in enumerate(groups):
        size = 1 + len(rows)
        if k % 2 == 1:
            bands(ax, [(n - 1 - (start + size - 1) - 0.5, n - 1 - start + 0.5)])
        start += size
    for i, (kind, v, p, note) in enumerate(bars):
        y = n - 1 - i
        if kind == "actual":
            ax.barh(y, v, height=0.72, color=ACTUAL)
            ax.text(v + 1.0, y, f"{v:.1f}%", va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
        else:
            ax.barh(y, v, height=0.72, color=CHANCE)
            txt = f"{v:.1f}%, $p$ {pfmt(p)}" + (f", {note}" if note else "")
            ax.text(v + 1.0, y, txt, va="center", ha="left", fontsize=7, color=TEXT_ORANGE if note else TEXT_CHANCE)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels[::-1], fontsize=7.5)
    for t, (kind, *_rest) in zip(ax.get_yticklabels()[::-1], bars):
        if kind == "actual":
            t.set_fontweight("bold"); t.set_fontsize(8)
        else:
            t.set_color(DGRAY)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(0, 108)
    ax.set_xticks([])
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_linewidth(0.6)
    ax.tick_params(axis="y", length=0, pad=4)
    title(fig, "Markets that rose, fell or held, actual years\nagainst years scrambled (% of markets)")
    legend_top(fig, [Patch(facecolor=ACTUAL, label="Actual years"), Patch(facecolor=CHANCE, label="Years scrambled (chance)")],
               1 - 0.43 / H)
    return {"appC_chance": fig}


# ================================================================ D: question 3 models, Figure 4's form
def models():
    cv = pd.read_csv(RESULTS / "q3" / "q3_cv_scores.csv")
    pt = pd.read_csv(RESULTS / "q3" / "q3_permutation_tests.csv")
    pt = pt[pt.test == "labels shuffled"]
    order = [("starting HHI only, tree", "Tree, starting\nHHI alone", (0.53, 0.54)),
             ("all, logit", "Logistic regression", (0.51, 0.51)),
             ("all, tree depth 3", "Tree of depth 3", (0.55, 0.54)),
             ("all, random forest", "Random forest", (0.58, 0.57)),
             ("all but starting HHI, random forest", "Random forest,\nno starting HHI", (0.52, 0.51))]
    lead, late = "lead FY12-14 vs FY18-20", "late FY21-22 vs FY24-25"
    rows = []
    for key, label, (p1, p2) in order:
        a = cv[(cv.pair == lead) & (cv.model == key)].bal_acc.iloc[0]
        b = cv[(cv.pair == late) & (cv.model == key)].bal_acc.iloc[0]
        close(a, p1, 0.005, label); close(b, p2, 0.005, label)
        q = pt[(pt.pair == lead) & (pt.model == key)]
        rows.append((label, a, b, None if q.empty else q.null_max.iloc[0]))
    n = len(rows)
    fig = plt.figure(figsize=(CW, 3.7))
    ax = fig.add_axes([0.335, 0.015, 0.645, 0.73])
    bands(ax, [(n - 1 - i - 0.5, n - 1 - i + 0.5) for i in range(n) if i % 2 == 1])
    for i, (label, a, b, nmax) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y + 0.25, a, height=0.24, color=ACTUAL)
        ax.text(a + 0.008, y + 0.25, f"{a:.2f}", va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
        ax.barh(y, b, height=0.24, color=BLUEGRAY)
        ax.text(b + 0.008, y, f"{b:.2f}", va="center", ha="left", fontsize=7.5, color=DGRAY)
        if nmax is None:
            ax.text(1 / 3 + 0.01, y - 0.25, "not tested on shuffled labels", va="center", ha="left", fontsize=7, color=DGRAY)
        else:
            ax.barh(y - 0.25, nmax, height=0.24, color=CHANCE)
            ax.text(nmax + 0.008, y - 0.25, f"{nmax:.2f}", va="center", ha="left", fontsize=7.5, color=TEXT_CHANCE)
    ax.axvline(1 / 3, color=DGRAY, lw=0.8, ls=(0, (3, 2)), zorder=4)
    ax.text(1 / 3 + 0.006, n - 0.35, "guessing 0.33", fontsize=7, color=DGRAY, ha="left", va="center")
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], linespacing=0.95)
    bar_axes(ax, n, 0.72)
    ax.set_ylim(-0.6, n - 0.15)
    title(fig, "Balanced accuracy of each question 3 model\n(rising, falling or neither, where guessing scores 0.33)")
    legend_top(fig, [Patch(facecolor=ACTUAL, label="FY12 to FY14, against FY18 to FY20"),
                     Patch(facecolor=BLUEGRAY, label="FY21 to FY22, against FY24 to FY25"),
                     Patch(facecolor=CHANCE, label="Refit on shuffled labels (highest score)")], 1 - 0.43 / 3.7, ncol=1)
    return {"appD_models": fig}


# ================================================================ D: the next-year short list, Figure 4's form
def shortlist():
    ew = pd.read_csv(RESULTS / "pred" / "early_warning_scores.csv").set_index("model")
    every, alone = ew.loc["everything, boosted trees"], ew.loc["starting HHI only (boosted trees)"]
    close(every.top10pct_hit_rate, 0.74, 0.005, "top tenth"); close(every.base_rate, 0.30, 0.005, "base")
    close(every.share_of_crossings_caught_top10, 0.25, 0.005, "quarter")
    groups = [("Crossed 2,500\nthe next year", [(100 * every.top10pct_hit_rate, ORANGE), (100 * alone.top10pct_hit_rate, ACTUAL),
                                                 (100 * every.base_rate, BLUEGRAY)]),
              ("Share of all\nnext-year crossings", [(100 * every.share_of_crossings_caught_top10, ORANGE),
                                                      (100 * alone.share_of_crossings_caught_top10, ACTUAL)])]
    fig = plt.figure(figsize=(CW, 2.45))
    ax = fig.add_axes([0.30, 0.02, 0.68, 0.56])
    ylabels, y = [], 0
    pos = []
    for g, bars in groups[::-1]:
        for v, colour in bars[::-1]:
            pos.append((y, v, colour)); y += 1
        ylabels.append((y - (len(bars) + 1) / 2, g)); y += 0.6
    for yy, v, colour in pos:
        ax.barh(yy, v, height=0.72, color=colour)
        ax.text(v + 1.5, yy, f"{v:.0f}%", va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
    ax.set_yticks([p for p, _ in ylabels])
    ax.set_yticklabels([g for _, g in ylabels], linespacing=0.95)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, y - 0.4)
    ax.set_xticks([])
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_linewidth(0.6)
    ax.tick_params(axis="y", length=0, pad=4)
    title(fig, "Markets below 2,500 that crossed it the next\nyear, FY19 to FY24 (% of markets)")
    legend_top(fig, [Patch(facecolor=ORANGE, label="Top tenth, model with every feature"),
                     Patch(facecolor=ACTUAL, label="Top tenth, current HHI alone"),
                     Patch(facecolor=BLUEGRAY, label="All markets below 2,500")], 1 - 0.43 / 2.45, ncol=1)
    return {"appD_shortlist": fig}


# ================================================================ E: competition checks, Figure 4's pairs
def competition():
    c = pd.read_csv(B027 / "b027_p8_competed.csv")
    c = c[c.label == "as recorded, before A-008's bid rules"]
    g = lambda fy, conc, col: c[(c.fiscal_year == fy) & (c.markets.str.startswith("above") == conc)][col].iloc[0]  # noqa: E731
    rows = [("Dollars competed, FY25", g(2025, True, "competed_share_pct"), g(2025, False, "competed_share_pct"), (91.2, 88.3)),
            ("Dollars that drew one\noffer, FY25", g(2025, True, "one_offer_share_of_all_net_pct"), g(2025, False, "one_offer_share_of_all_net_pct"), (10.1, 15.5)),
            ("Dollars that drew one\noffer, FY12", g(2012, True, "one_offer_share_of_all_net_pct"), g(2012, False, "one_offer_share_of_all_net_pct"), (12.6, 21.6))]
    for label, a, b, (pa, pb) in rows:
        close(a, pa, 0.05, label); close(b, pb, 0.05, label)
    rows = [r[:3] for r in rows] + [("Spending passed 1.25\ntimes first obligation", 26.3, 32.4), ("Passed 1.5 times", 22.1, 27.6),
                                     ("Passed 2 times", 17.3, 22.3), ("Passed 3 times", 11.9, 15.8),
                                     ("Ceiling more\nthan doubled", 8.1, 7.5)]  # from report_inputs/B-028/b028_growth.csv, recomputed by tools/check_growth_rows.py
    n = len(rows)
    H = 0.82 + n * 0.34
    fig = plt.figure(figsize=(CW, H))
    ax = fig.add_axes([0.40, 0.02 / H, 0.58, n * 0.34 / H])
    bands(ax, [(n - 1 - i - 0.5, n - 1 - i + 0.5) for i in range(n) if i % 2 == 1])
    for i, (label, a, b) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y + 0.19, a, height=0.36, color=ORANGE)
        ax.text(a + 1.0, y + 0.19, f"{a:.1f}%", va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
        ax.barh(y - 0.19, b, height=0.36, color=BLUEGRAY)
        ax.text(b + 1.0, y - 0.19, f"{b:.1f}%", va="center", ha="left", fontsize=7.5, color=DGRAY)
    ax.axhline(n - 3.5, color=MGRAY, lw=0.6, xmin=-0.6, clip_on=False)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in rows][::-1], linespacing=0.95)
    bar_axes(ax, n, 108)
    title(fig, "Concentrated against less concentrated markets\n(% of dollars, and below the line, % of awards of\n"
               "\\$1 million or more signed FY12 to FY20)")
    legend_top(fig, [Patch(facecolor=ORANGE, label="Concentrated (HHI above 2,500)"), Patch(facecolor=BLUEGRAY, label="Less concentrated")],
               1 - 0.56 / H, ncol=2)
    return {"appE_competition": fig}


# ================================================================ F: Energy's site contracts, Figure 2's form
def energy():
    p6 = pd.read_csv(B027 / "b027_p6_doe_three_ways.csv")
    years = np.arange(2008, 2026)
    main = p6[p6.version.str.startswith("Part 35 main")].iloc[0]
    one = p6[p6.version.str.startswith("DOE's site contracts as one market")].iloc[0]
    v_main = np.array([main[f"share_fy{y}_pct"] for y in years]); v_one = np.array([one[f"share_fy{y}_pct"] for y in years])
    close(v_main[0], 41.6, 0.05, "main FY08"); close(v_main[-1], 54.6, 0.05, "main FY25"); close(v_one[-1], 47.4, 0.05, "one FY25")
    close(main["fy2012_2014_vs_fy2018_2020_change_points"], 3.4, 0.05, "main rise"); close(one["fy2012_2014_vs_fy2018_2020_change_points"], 0.1, 0.05, "one rise")
    fig = plt.figure(figsize=(CW, 2.45))
    ax = fig.add_axes([0.115, 0.165, 0.735, 0.63])
    ax.axvspan(2012.5, 2018.5, ymax=(53.5 - 30) / 30, color="#E3E6EB", lw=0, zorder=0)   # stops below the legend
    ax.text(2015.5, 50.5, "sites\nre-awarded", fontsize=7, color=TEXT_GRAY, ha="center", va="center", linespacing=1.0)
    for vals, colour, width, size in ((v_one, BLUEGRAY, 1.2, 2.4), (v_main, ORANGE, 1.6, 2.8)):
        ax.plot(years, vals, color=colour, lw=width, marker="o", ms=size, zorder=3)
    ax.text(2008, v_main[0] + 1.6, f"{v_main[0]:.1f}%", color=ORANGE, fontsize=8, va="bottom", ha="center", weight="bold")
    ax.text(2025.6, v_main[-1], f"{v_main[-1]:.1f}%", color=ORANGE, fontsize=8, va="center", ha="left", weight="bold", clip_on=False)
    ax.text(2025.6, v_one[-1], f"{v_one[-1]:.1f}%", color=TEXT_GRAY, fontsize=8, va="center", ha="left", weight="bold", clip_on=False)
    year_axis(ax, 2007.3, 2025.5, [2008, 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024])
    ax.set_ylim(30, 60)
    ax.set_yticks([30, 40, 50, 60]); ax.set_yticklabels(["30%", "40%", "50%", "60%"])
    title(fig, "% of civilian contract dollars in highly concentrated\nmarkets (HHI above 2,500)")
    boxed_legend(ax, [Line2D([], [], color=ORANGE, lw=1.6, marker="o", ms=2.8, label="Energy's site contracts as filed"),
                      Line2D([], [], color=BLUEGRAY, lw=1.2, marker="o", ms=2.4, label="Energy's site contracts as one market")])
    return {"appF_energy": fig}


# ================================================================ G: the VA market's HHI, Figure 2's form
def va_hhi():
    d = pd.read_csv(B027 / "b027_p4_va.csv")
    d = d[d.market == "VA outside care (Q201, G007, Q999 as one market)"].sort_values("fiscal_year")
    chk = pd.read_csv(CHECKS / "va_outside_care_hhi_by_year.csv").set_index("fiscal_year")
    for _, r in d.iterrows():
        close(r.hhi, chk.loc[r.fiscal_year, "hhi_market_table"], 0.06, f"VA {r.fiscal_year}")
    hh = d.set_index("fiscal_year").hhi
    close(hh[2015], 776, 0.5, "FY15"); close(hh[2016], 2637, 0.5, "FY16"); close(hh[2025], 5181, 0.6, "FY25")
    assert (hh.loc[2016:] > 2500).all() and (hh.loc[:2015] < 2500).all()
    fig = plt.figure(figsize=(CW, 2.45))
    ax = fig.add_axes([0.14, 0.165, 0.71, 0.63])
    a0, a1 = 2019.5, 2023.5 + 7.5 / 12
    ax.axvspan(a0, a1, color="#E3E6EB", lw=0, zorder=0)
    ax.text((a0 + a1) / 2, 150, "years the dental\naudit covers", fontsize=7, color=TEXT_GRAY, ha="center", va="bottom", linespacing=1.0)
    ax.axhline(2500, color=MGRAY, lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax.text(2011.6, 2580, "2,500", color=DGRAY, fontsize=7, ha="left", va="bottom")
    ax.plot(hh.index, hh.values, color=ORANGE, lw=1.6, marker="o", ms=2.8, zorder=3)
    for fy, dx, dy, ha, va_ in ((2015, -0.2, 120, "right", "bottom"), (2016, 0.25, -150, "left", "top")):
        ax.text(fy + dx, hh[fy] + dy, f"{int(hh[fy] + 0.5):,}", ha=ha, va=va_, fontsize=8, color=ORANGE, weight="bold")
    ax.text(2025.6, hh[2025], f"{int(hh[2025] + 0.5):,}", color=ORANGE, fontsize=8, va="center", ha="left", weight="bold", clip_on=False)
    year_axis(ax, 2011.5, 2025.5, [2012, 2014, 2016, 2018, 2020, 2022, 2024])
    ax.set_ylim(0, 7000)
    ax.set_yticks([0, 2500, 5000]); ax.set_yticklabels(["0", "2,500", "5,000"])
    title(fig, "HHI of the VA's outside-care market\n(Q201, G007 and Q999 as one market)")
    return {"appG_va_hhi": fig}


# ================================================================ G: the dental overpayment, Figure 3's form
def dental():
    optum, triwest, rate = 783.4, 127.3, 648.7  # VA OIG (2025), as the report prints them
    close(optum + triwest, 910.7, 0.05, "total")
    fig = plt.figure(figsize=(CW, 2.45))
    ax = fig.add_axes([0.20, 0.02, 0.78, 0.52])
    ax.barh(1, rate, height=0.55, color=ORANGE)
    ax.barh(1, optum - rate, left=rate, height=0.55, color=BLUEGRAY)
    ax.barh(0, triwest, height=0.55, color=BLUEGRAY)
    ax.text(rate / 2, 1, "\\$648.7M", ha="center", va="center", fontsize=7.5, color="white", weight="bold")
    ax.text(optum + 12, 1, f"\\${optum:.1f}M", ha="left", va="center", fontsize=7.5, color=NAVY, weight="bold")
    ax.text(triwest + 12, 0, f"\\${triwest:.1f}M", ha="left", va="center", fontsize=7.5, color=NAVY, weight="bold")
    ax.set_yticks([0, 1]); ax.set_yticklabels(["TriWest", "Optum"])
    bar_axes(ax, 2, 1000)
    title(fig, "What the VA paid each firm above what the firm\npaid dentists, FY20 to May 2024 (\\$ million)")
    legend_top(fig, [Patch(facecolor=ORANGE, label="From a mistaken rise in Optum's dental rates"),
                     Patch(facecolor=BLUEGRAY, label="Other overpayment")], 1 - 0.43 / 2.45, ncol=1)
    return {"appG_dental": fig}


def schematics():
    """The pipeline and the six paths keep Figure 1's full-width form: taken from v6, with 8-point titles."""
    v6 = runpy.run_path(str(HERE / "make_appendix_figures_v6.py"), run_name="lib")
    v6["pipeline"].__globals__["FT"] = 8   # the functions read the module's own globals, not runpy's copy
    figs = {}
    plt.rcParams.update(v6["RC"])
    figs.update(v6["pipeline"]())
    figs.update(v6["paths"]())
    plt.rcParams.update(RC)
    return figs, v6["SAVE"]


def draw_all():
    plt.rcParams.update(RC)
    figs = {}
    for f in (change_by_market, change_by_kind, top5):
        plt.rcParams.update(RC); figs.update(f())
    figs.update(distribution())
    for f in (kinds, cutoffs, chance, models, shortlist, competition, energy, va_hhi, dental):
        plt.rcParams.update(RC); figs.update(f())
    return figs


def save(figs, wide=None, wide_save=None):
    OUT.mkdir(exist_ok=True)
    for name, fig in figs.items():
        fig.savefig(OUT / f"{name}.pdf", metadata={"CreationDate": None})
        fig.savefig(OUT / f"{name}.png", dpi=200)
        plt.close(fig)
    for name, fig in (wide or {}).items():
        fig.savefig(OUT / f"{name}.pdf", metadata={"CreationDate": None}, **wide_save)
        fig.savefig(OUT / f"{name}.png", dpi=200, **wide_save)
        plt.close(fig)


if __name__ == "__main__":
    wide, ws = schematics()
    save(draw_all(), wide, ws)
    print("wrote", sorted(p.name for p in OUT.glob("app*.pdf")))
