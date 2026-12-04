"""Shared rules and helpers for the final report's figures and checks.

The figure and check scripts load this file for its rules (the six market paths in
classify(), weighted quantiles and the colors). Run by itself, it draws an earlier
figure set into ../figures_v3/ from the checked result tables in report_inputs/B-027/
and report_inputs/B-030/.

Run from the repo:  python tools/make_report_figures.py
Optional argument: a fy2025-pilot folder to read the tables from instead.

Figure 4's shuffled bars repeat the within-market shuffle of the years
(20,000 shuffles, seed 20261130), which takes about two minutes.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
PILOT = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else None  # optional: a fy2025-pilot folder
INPUTS = PILOT / ".tmp" if PILOT else HERE.parent / "report_inputs"  # the result tables
B027 = INPUTS / "B-027"
B030 = INPUTS / "B-030"
OUT = HERE.parent / "figures_v3"  # made only when this file runs by itself

# Colour roles, the same in every figure.
#   ORANGE: the focal series (concentrated markets, VA, the civilian share).
#   GRAY:   the comparison series or the rest.
#   NAVY:   reference lines, the second named series and plain text.
ORANGE, LORANGE = "#C8501E", "#E8A383"
GRAY, MGRAY, LGRAY = "#8C8C8C", "#BDBDBD", "#E3E3E3"
NAVY, LNAVY, XLNAVY = "#1F2A44", "#AEB8CC", "#DDE2EC"

# Type matches the report's Times body text (LaTeX mathptmx). STIX is a Times
# design that ships with matplotlib, so every machine draws the same letters
# and the PDFs embed it cleanly. Three sizes: 9 for axis titles and series
# names, 8 for notes and legends, 7 for tick labels.
plt.rcParams.update({
    "font.family": "STIXGeneral",
    "mathtext.fontset": "stix",
    "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 8, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "savefig.bbox": "tight", "savefig.dpi": 400, "pdf.fonttype": 42,
})

YEARS = [2008, 2012, 2016, 2020, 2024]


def year_axis(ax, ticks=YEARS):
    ax.set_xticks(ticks)
    ax.set_xticklabels([str(t) for t in ticks])
    ax.set_xlabel("Fiscal year")


def percent_axis(ax, ticks):
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"{t}%" for t in ticks])


def figure_1(va):
    """How the HHI works: example markets split into firm shares."""
    v25 = va[va.fiscal_year == 2025].iloc[0]
    rest = 100 - v25.top1_share_pct - v25.top2_share_pct
    va_hhi = int(np.floor(v25.hhi + 0.5))
    rows = [("One firm", [100], 10000),
            ("VA outside care, FY25", [v25.top1_share_pct, v25.top2_share_pct] + [rest / 40] * 40, va_hhi),
            ("Two equal firms", [50, 50], 5000),
            ("Four equal firms", [25] * 4, 2500),
            ("Ten equal firms", [10] * 10, 1000)]
    fig, ax = plt.subplots(figsize=(1.95, 1.85))
    for i, (label, shares, hhi) in enumerate(rows):
        y = len(rows) - 1 - i
        hot = hhi > 2500
        left = 0
        for j, s in enumerate(shares):
            colour = (ORANGE if j % 2 == 0 else LORANGE) if hot else (GRAY if j % 2 == 0 else MGRAY)
            ax.barh(y, s, left=left, height=0.64, color=colour, edgecolor="white", linewidth=0.5 if s >= 2 else 0)
            left += s
        ax.text(104, y, f"{hhi:,}", va="center", ha="left", fontsize=8, color=ORANGE if hot else NAVY)
    # Name the two firms inside the VA bar.
    y_va = len(rows) - 2
    ax.text(v25.top1_share_pct / 2, y_va, "Optum", ha="center", va="center", fontsize=7, color="white")
    ax.text(v25.top1_share_pct + v25.top2_share_pct / 2, y_va, "TriWest", ha="center", va="center", fontsize=7, color=NAVY)
    # The 2,500 threshold falls between the five-thousand and the two-and-a-half-thousand rows.
    ax.axhline(1.5, color=ORANGE, lw=0.7, ls="--")
    ax.text(0, len(rows) - 0.45, "Above the dashed line (HHI 2,500):\nhighly concentrated", ha="left", va="bottom",
            fontsize=7, color=NAVY, linespacing=0.95)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1])
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 50, 100])
    ax.set_xticklabels(["0%", "50%", "100%"])
    ax.set_xlabel("Each firm's share of the market's dollars")
    ax.text(104, len(rows) - 0.45, "HHI", ha="left", va="bottom", fontsize=8, color=NAVY)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    fig.savefig(OUT / "fig1_hhi_explained.pdf")
    return fig


def figure_2(series):
    """Share of civilian dollars above HHI 2,500, with and without VA."""
    years = series.fiscal_year.values
    all_civ = series["all civilian"].values
    no_va = series["without VA (agency 036)"].values
    fig, ax = plt.subplots(figsize=(2.45, 1.9))
    for x in (2011.5, 2020.5):  # the FY2012 and FY2021 product code changes
        ax.axvline(x, color=MGRAY, lw=0.7, ls=":", zorder=0)
        ax.text(x - 0.2, 32.4, "codes\nchanged", fontsize=7, color=GRAY, va="bottom", ha="right", linespacing=0.95)
    for values, colour, width in ((no_va, GRAY, 1.2), (all_civ, ORANGE, 1.7)):
        ax.plot(years, values, color=colour, lw=width, marker="o", ms=2.4, zorder=3)
        slope, intercept = np.polyfit(years, values, 1)
        ax.plot(years, slope * years + intercept, color=colour, lw=0.8, ls="--", zorder=2)
    ax.text(2025.6, all_civ[-1], "All civilian\nagencies", color=ORANGE, fontsize=9, va="center", ha="left", linespacing=0.95)
    ax.text(2025.6, no_va[-1] - 1.4, "Civilian\nwithout VA", color=GRAY, fontsize=9, va="center", ha="left", linespacing=0.95)
    ax.set_xlim(2007.4, 2025.6)
    year_axis(ax)
    ax.set_ylim(32, 57)
    percent_axis(ax, [35, 40, 45, 50, 55])
    ax.set_ylabel("Share of civilian contract dollars\nin markets above HHI 2,500", linespacing=1.0)
    fig.savefig(OUT / "fig2_share_by_year.pdf")
    return fig


# Published VA outside-care totals, $ billions (report Table G1)
PUBLISHED = {2012: 4.48, 2013: 4.8, 2014: 8.2, 2015: 8.9, 2016: 12.3, 2017: 13.6, 2018: 14.9,
             2019: 13.6, 2021: 17.6, 2023: 26.7, 2025: 36.0}


def figure_3(va):
    """VA outside care: contract dollars by firm, with published totals on top."""
    years = va.fiscal_year.values
    dollars = va.dollars.values / 1e9
    top_two = dollars * (va.top1_share_pct + va.top2_share_pct).values / 100
    other = dollars - top_two
    rest = np.array([max(PUBLISHED[y] - d, 0) if y in PUBLISHED else 0 for y, d in zip(years, dollars)])
    fig, ax = plt.subplots(figsize=(3.0, 1.95))
    ax.bar(years, top_two, color=ORANGE, width=0.72, label="Contracts: each year's top two firms")
    ax.bar(years, other, bottom=top_two, color=GRAY, width=0.72, label="Contracts: all other firms")
    ax.bar(years, rest, bottom=dollars, color="white", width=0.72, edgecolor=GRAY,
           linestyle=(0, (2, 1.5)), linewidth=0.6, label="Rest of VA's published total")
    for y, text, align in ((2012, "$4.5B", "left"), (2018, "$14.9B", "center"), (2025, "$36B+", "center")):
        ax.text(y - 0.36 if align == "left" else y, PUBLISHED[y] + 0.8, text, ha=align, va="bottom", fontsize=7, color=NAVY)
    ax.set_xlim(2011.4, 2025.6)
    year_axis(ax, [2012, 2016, 2020, 2024])
    ax.set_ylim(0, 41)
    ax.set_yticks([0, 10, 20, 30, 40])
    ax.set_yticklabels(["$0", "$10B", "$20B", "$30B", "$40B"])
    ax.set_ylabel("VA spending on outside care\n(nominal dollars)", linespacing=1.0)
    ax.legend(loc="upper left", fontsize=8, handlelength=1.0, handletextpad=0.4, borderaxespad=0.1, labelspacing=0.3)
    fig.savefig(OUT / "fig3_va_outside_care.pdf")
    return fig


# ---------- Figure 4: market paths against shuffled years ----------

_T = np.arange(9.0) - 4.0


def classify(H, spike=1000):
    """Path of each market's HHI over FY2012 to FY2020 (rules in report Appendix C)."""
    n = len(H)
    out = np.full(n, "flat or other", dtype=object)
    rise = H[:, -1] - H[:, 0]
    slope = (H * _T).sum(1) / (_T ** 2).sum()
    dif = np.diff(H, axis=1)
    k, kd = dif.argmax(1), dif.argmin(1)
    big, small = dif.max(1), dif.min(1)
    sr = (slope >= 100) & (rise > 0) & (big <= 0.5 * rise)
    sf = (slope <= -100) & (rise < 0) & (small >= 0.5 * rise)
    after = np.arange(9)[None, :]
    lvl_u, lvl_d = H[np.arange(n), k + 1], H[np.arange(n), kd + 1]
    stay_u = np.where(after > (k + 1)[:, None], np.abs(H - lvl_u[:, None]) <= 250, True).all(1)
    stay_d = np.where(after > (kd + 1)[:, None], np.abs(H - lvl_d[:, None]) <= 250, True).all(1)
    su = (rise >= 500) & (big > 0.5 * rise) & stay_u
    sd = (rise <= -500) & (small < 0.5 * rise) & stay_d
    m1, m2 = H[:, :3].mean(1), H[:, -3:].mean(1)
    sp = ((H - np.maximum(m1, m2)[:, None]) >= spike).any(1)
    done = np.zeros(n, bool)
    for lab, m in (("steady rise", sr), ("one step up", su), ("steady fall", sf), ("one step down", sd), ("spike and return", sp)):
        sel = m & ~done
        out[sel] = lab
        done |= sel
    return out


GROUPS = {"One-year jump,\nthen fell back": ["spike and return"],
          "No clear pattern": ["flat or other"],
          "Rose and held": ["steady rise", "one step up"],
          "Fell and held": ["steady fall", "one step down"]}


def path_shares(market_years, reps=20000, seed=20261130):
    """Real and shuffled share of markets on each path, in percent."""
    d = market_years[(market_years.fiscal_year >= 2012) & (market_years.fiscal_year <= 2020)]
    H = d.pivot_table(index=["agency", "market"], columns="fiscal_year", values="hhi").dropna().values.astype(float)

    def shares(labels):
        return {g: 100 * np.isin(labels, members).mean() for g, members in GROUPS.items()}

    real = shares(classify(H))
    rng = np.random.default_rng(seed)
    draws = [shares(classify(rng.permuted(H, axis=1))) for _ in range(reps)]
    shuffled = {g: float(np.mean([s[g] for s in draws])) for g in GROUPS}
    return len(H), real, shuffled


def figure_4(n, real, shuffled):
    fig, ax = plt.subplots(figsize=(2.2, 2.0))
    for i, g in enumerate(GROUPS):
        y = len(GROUPS) - 1 - i
        ax.barh(y + 0.18, real[g], height=0.34, color=ORANGE if g == "Rose and held" else GRAY)
        ax.text(real[g] + 1.2, y + 0.18, f"{real[g]:.0f}%", va="center", ha="left", fontsize=7, color=NAVY)
        ax.barh(y - 0.18, shuffled[g], height=0.34, color="white", edgecolor=GRAY, hatch="////", linewidth=0.6)
        ax.text(shuffled[g] + 1.2, y - 0.18, f"{shuffled[g]:.0f}%", va="center", ha="left", fontsize=7, color=GRAY)
    ax.set_yticks(range(len(GROUPS)))
    ax.set_yticklabels(list(GROUPS)[::-1], linespacing=0.95)
    ax.set_xlim(0, 72)
    ax.set_xticks([0, 20, 40, 60])
    ax.set_xticklabels(["0%", "20%", "40%", "60%"])
    ax.set_xlabel(f"Share of the {n:,} civilian markets")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.legend(handles=[Patch(facecolor=GRAY, label="Actual years"),
                       Patch(facecolor="white", edgecolor=GRAY, hatch="////", label="Years shuffled")],
              loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, fontsize=8, handlelength=1.2,
              columnspacing=1.0, borderaxespad=0.2)
    fig.savefig(OUT / "fig4_market_paths.pdf")
    return fig


# ---------- Appendix figures ----------

def weighted_quantiles(values, weights, qs):
    order = np.argsort(values)
    values, weights = values[order], weights[order]
    cum = np.cumsum(weights) / weights.sum()
    return [values[np.searchsorted(cum, q)] for q in qs]


def figure_d1(market_years):
    """Distribution of HHI by year: dollar-weighted market percentiles, and agencies."""
    pos = market_years[(market_years.hhi.notna()) & (market_years.market_net > 0)]
    rows = []
    for year, d in pos.groupby("fiscal_year"):
        rows.append([year] + weighted_quantiles(d.hhi.values, d.market_net.values, [0.1, 0.25, 0.5, 0.75, 0.9]))
    dist = pd.DataFrame(rows, columns=["fy", "p10", "p25", "p50", "p75", "p90"])
    agencies = (pos.groupby(["fiscal_year", "agency"])
                .apply(lambda d: pd.Series({"net": d.market_net.sum(), "hhi": np.average(d.hhi, weights=d.market_net)}))
                .reset_index())
    agencies = agencies[agencies.net >= 1e9]
    years = sorted(agencies.fiscal_year.unique())

    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.3), gridspec_kw={"wspace": 0.5})
    ax = axs[0]
    ax.fill_between(dist.fy, dist.p10, dist.p90, color=XLNAVY, lw=0)
    ax.fill_between(dist.fy, dist.p25, dist.p75, color=LNAVY, lw=0)
    ax.plot(dist.fy, dist.p50, color=NAVY, lw=1.6, marker="o", ms=2.4)
    ax.axhline(2500, color=ORANGE, lw=0.8, ls="--")
    ax.text(2012.2, 8300, "10th to 90th percentile", fontsize=8, color=NAVY)
    ax.text(2012.2, 3450, "25th to 75th", fontsize=8, color=NAVY)
    ax.text(2019.2, 1250, "Median", fontsize=8, color=NAVY)
    ax.text(2025.7, 2500, "2,500", fontsize=7, color=ORANGE, va="center", ha="left")
    year_axis(ax, [2012, 2016, 2020, 2024])
    ax.set_xlim(2011.6, 2025.4)
    ax.set_ylim(0, 10400)
    ax.set_yticks([0, 2500, 5000, 7500, 10000])
    ax.set_yticklabels(["0", "2,500", "5,000", "7,500", "10,000"])
    ax.set_ylabel("HHI of the market")
    ax.set_title("HHI of the market each dollar went to")
    ax.text(-0.25, 1.06, "a", transform=ax.transAxes, fontweight="bold", fontsize=10)

    ax = axs[1]
    ax.boxplot([agencies[agencies.fiscal_year == y].hhi.values for y in years], positions=years, widths=0.6,
               patch_artist=True, medianprops=dict(color=NAVY, lw=1.1),
               boxprops=dict(facecolor=LGRAY, edgecolor=GRAY, lw=0.6), whiskerprops=dict(color=GRAY, lw=0.6),
               capprops=dict(color=GRAY, lw=0.6), flierprops=dict(marker="o", ms=2.5, mfc="white", mec=GRAY, mew=0.6))
    va = agencies[agencies.agency == "036"].sort_values("fiscal_year")
    nasa = agencies[agencies.agency == "080"].sort_values("fiscal_year")
    ax.plot(va.fiscal_year, va.hhi, color=ORANGE, marker="o", ms=3, lw=1.2, zorder=4)
    ax.plot(nasa.fiscal_year, nasa.hhi, color=NAVY, marker="s", ms=2.5, lw=0.8, zorder=4)
    ax.text(2025.7, nasa.hhi.iloc[-1] + 250, "NASA", color=NAVY, fontsize=9, va="center")
    ax.text(2025.7, va.hhi.iloc[-1] - 250, "VA", color=ORANGE, fontsize=9, va="center")
    ax.text(2025.7, 2500, "2,500", fontsize=7, color=ORANGE, va="center")
    ax.axhline(2500, color=ORANGE, lw=0.8, ls="--")
    ax.set_xlim(2011.3, 2025.6)
    year_axis(ax, [2012, 2016, 2020, 2024])
    ax.set_ylim(0, 9000)
    ax.set_yticks([0, 2000, 4000, 6000, 8000])
    ax.set_yticklabels(["0", "2,000", "4,000", "6,000", "8,000"])
    ax.set_ylabel("Dollar-weighted HHI of the agency")
    ax.set_title("Agencies buying $1B or more a year")
    ax.text(-0.25, 1.06, "b", transform=ax.transAxes, fontweight="bold", fontsize=10)
    fig.savefig(OUT / "figD1_hhi_distribution.pdf")
    return fig


def figure_e1(series):
    """Civilian against Defense, share of each group's dollars above HHI 2,500."""
    p9 = pd.read_csv(B027 / "b027_p9_defense_and_kinds.csv")
    defense = p9[p9.group == "Defense"].sort_values("fiscal_year")
    fig, ax = plt.subplots(figsize=(2.7, 1.9))
    ax.plot(series.fiscal_year, series["all civilian"], color=ORANGE, lw=1.7, marker="o", ms=2.4)
    ax.plot(defense.fiscal_year, defense.share_above_2500_pct, color=NAVY, lw=1.2, marker="s", ms=2.2)
    ax.text(2025.6, series["all civilian"].iloc[-1], "Civilian", color=ORANGE, fontsize=9, va="center")
    ax.text(2025.6, defense.share_above_2500_pct.iloc[-1] - 1.8, "Defense", color=NAVY, fontsize=9, va="center")
    ax.set_xlim(2007.4, 2025.6)
    year_axis(ax)
    ax.set_ylim(32, 57)
    percent_axis(ax, [35, 40, 45, 50, 55])
    ax.set_ylabel("Share of each group's contract\ndollars in markets above HHI 2,500", linespacing=1.0)
    fig.savefig(OUT / "figE1_defense.pdf")
    return fig


def load():
    series = pd.read_csv(B027 / "b027_p3_series.csv")
    va_all = pd.read_csv(B027 / "b027_p4_va.csv")
    va = va_all[va_all.market.str.startswith("VA outside care (Q201, G007, Q999")].sort_values("fiscal_year")
    market_years = pd.read_csv(B030 / "b030_market_years.csv", dtype={"agency": str, "market": str}, low_memory=False)
    return series, va, market_years


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    series, va, market_years = load()
    n, real, shuffled = path_shares(market_years)
    pd.DataFrame({"path": list(GROUPS), "actual_pct": [real[g] for g in GROUPS],
                  "shuffled_pct": [shuffled[g] for g in GROUPS]}).to_csv(OUT / "fig4_path_shares.csv", index=False)
    for fig in (figure_1(va), figure_2(series), figure_3(va), figure_4(n, real, shuffled),
                figure_d1(market_years), figure_e1(series)):
        plt.close(fig)
    print("wrote", sorted(p.name for p in OUT.glob("*")))
