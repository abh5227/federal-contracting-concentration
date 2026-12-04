"""Version 5: the same figure set in Times (FreeSerif, the TrueType version of the report's URW Nimbus Roman), the report's body font, on the pale panel
every report figure shares.

Make Figure 4 of the final report (figures_v5).

The path each market's HHI took from FY12 to FY20, for the 6,826 civilian
markets scored in every one of those years, against the same markets with each
market's years shuffled. The shares come from path_shares() in
make_report_figures.py, which applies the report's path rules (Appendix C) to
the checked market-year table report_inputs/B-030/b030_market_years.csv
and averages 20,000 shuffles of each market's years (seed 20261130). That takes
about two minutes. Writes ../figures_v4/fig4_path_shares.csv and
../figures_v4/fig4_market_paths.pdf at the report's column width (3.25 inches).

Run from the repo:  python tools/make_figure4_v5.py
Reads the result tables in report_inputs/. Optional arguments: a fy2025-pilot
folder to read them from instead, and an output folder.
"""
import runpy
import sys
from pathlib import Path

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

NAVY, ACTUAL, CHANCE, CHANCE_TEXT, ORANGE, BAND = "#1F2A44", "#46597A", "#A9C6E6", "#3B6EA5", "#C8501E", "#FBEBDF"
plt.rcParams.update({
    "font.family": "FreeSerif", "mathtext.fontset": "custom", "mathtext.rm": "FreeSerif", "mathtext.it": "FreeSerif:italic", "mathtext.bf": "FreeSerif:bold", "pdf.fonttype": 42,
    "font.size": 9, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 8,
    "savefig.bbox": "standard", "figure.facecolor": "#F1F3F6", "savefig.facecolor": "#F1F3F6", "axes.facecolor": "#F1F3F6",
})

# Paths in the order the text takes them up, with the report's names for them.
ORDER = [("Rose and held", "Rose and held"),
         ("One-year jump, then fell back", "One-year jump,\nthen fell back"),
         ("Fell and held", "Fell and held"),
         ("No clear pattern", "No clear pattern")]


def compute():
    """Actual and shuffled share of markets on each path, in percent."""
    sys.argv = [sys.argv[0], *([str(PILOT)] if PILOT else [])]
    # Loading the rules also loads that script's plot settings, so keep them from carrying over to this figure.
    with matplotlib.rc_context():
        figs = runpy.run_path(str(HERE / "make_report_figures.py"), run_name="rules_only")
    market_years = pd.read_csv(INPUTS / "B-030" / "b030_market_years.csv",
                               dtype={"agency": str, "market": str}, low_memory=False)
    n, real, shuffled = figs["path_shares"](market_years)
    shares = pd.DataFrame({"path": [g.replace("\n", " ") for g in real], "actual_pct": [real[g] for g in real],
                           "shuffled_pct": [shuffled[g] for g in real]})
    return n, shares, coverage(market_years)


def coverage(market_years):
    """Share of all markets scored in any year FY12 to FY20, and of their net dollars, held by those scored in every year."""
    d = market_years[(market_years.fiscal_year >= 2012) & (market_years.fiscal_year <= 2020)]
    hhi = d.pivot_table(index=["agency", "market"], columns="fiscal_year", values="hhi")
    seen, every = hhi.notna().any(axis=1), hhi.notna().all(axis=1)
    net = d.groupby(["agency", "market"]).market_net.sum()
    return {"markets_seen": int(seen.sum()), "markets_every_year": int(every.sum()),
            "pct_of_markets": 100 * every.sum() / seen.sum(),
            "pct_of_net_dollars": 100 * net.loc[hhi.index[every]].sum() / net.sum()}


def draw(n, shares, cov, out):
    sh = shares.assign(path=shares["path"].str.replace(r"\s+", " ", regex=True)).set_index("path")
    fig = plt.figure(figsize=(3.25, 2.45))
    ax = fig.add_axes([0.30, 0.01, 0.68, 0.625])
    for i, (key, label) in enumerate(ORDER):
        y = len(ORDER) - 1 - i
        a, s = sh.loc[key, "actual_pct"], sh.loc[key, "shuffled_pct"]
        if key == "Rose and held":
            # The paragraph's finding: a pale band behind the pair and the gap in markets, as the text gives it.
            ax.axhspan(y - 0.47, y + 0.47, xmin=-0.42, xmax=1.0, color=BAND, zorder=0, clip_on=False, linewidth=0)
            extra = round((a - s) / 100 * n)
            ax.text(a + 16.0, y, f"About {round(extra, -1):,.0f} more markets\nthan chance", va="center", ha="left",
                    fontsize=7.5, color=ORANGE, linespacing=1.1)
        ax.barh(y + 0.19, a, height=0.36, color=ACTUAL)
        ax.text(a + 1.0, y + 0.19, f"{a:.1f}%", va="center", ha="left", fontsize=7.5, color=NAVY, weight="bold")
        ax.barh(y - 0.19, s, height=0.36, color=CHANCE)
        ax.text(s + 1.0, y - 0.19, f"{s:.1f}%", va="center", ha="left", fontsize=7.5, color=CHANCE_TEXT)
    ax.set_yticks(range(len(ORDER)))
    ax.set_yticklabels([label for _, label in ORDER][::-1], linespacing=0.95)
    for t, (key, _) in zip(ax.get_yticklabels()[::-1], ORDER):
        if key == "Rose and held":
            t.set_fontweight("bold")
    ax.set_xlim(0, 72)
    ax.set_ylim(-0.6, len(ORDER) - 0.4)
    ax.set_xticks([])
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_linewidth(0.6)
    ax.tick_params(axis="y", length=0, pad=4)
    fig.text(0.02, 0.985, "How each market\u2019s HHI moved, FY12 to FY20\n(% of markets with a score in every year, which are\n"
             f"{cov['pct_of_markets']:.0f}% of civilian markets but hold {cov['pct_of_net_dollars']:.0f}% of the dollars)",
             fontsize=8, color=NAVY, weight="bold", ha="left", va="top", linespacing=1.15)
    fig.legend(handles=[Patch(facecolor=ACTUAL, label="Actual years"),
                        Patch(facecolor=CHANCE, label="Years shuffled (chance)")],
               loc="upper left", bbox_to_anchor=(0.02, 0.785), ncol=2, fontsize=7.5, frameon=False,
               handlelength=1.1, handleheight=0.9, handletextpad=0.4, columnspacing=1.2, borderaxespad=0)
    fig.savefig(out, metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    n, shares, cov = compute()
    shares.to_csv(OUT / "fig4_path_shares.csv", index=False)
    pd.DataFrame([cov]).to_csv(OUT / "fig4_coverage.csv", index=False)
    draw(n, shares, cov, OUT / "fig4_market_paths.pdf")
    print(shares.round(2).to_string(index=False))
    print(cov)
    print("wrote", OUT / "fig4_market_paths.pdf")
