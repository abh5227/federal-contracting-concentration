# A broad trend or a few markets

This note asks whether the rise in civilian concentration since FY2012 is spread across many markets or comes from a few large ones. Markets are civilian agency x product code, bridged by the official crosswalk. Firms follow the rules without R4, and VA's three outside care codes count as one market. Every figure comes from the p35 tables in this folder.

## How many markets carry the rise?

A few carry all of it.

- **FY2012 to FY2014 against FY2018 to FY2020.** The civilian share above 2,500 rose 3.922 points. VA outside care alone adds 3.095 points. The top 5 markets add 9.058 points, and all the other markets together take away 5.136 (p35_change_summary.csv).
- **The markets-changing piece of that rise.** It is 2.675 points. VA outside care carries 1.764 points (66%) and USAID's R414 0.872 (33%). Together they carry 98.6% (p35_change_by_market.csv).
- **FY2012 to FY2014 against FY2023 to FY2025.** The rise is 10.901 points. Two markets reach all of it, and the markets outside the top 10 take away 8.594 points.

## What is left without them?

Little (p35_leave_out.csv).

- **The FY2008 to FY2025 trend.** It is 0.688 points a year with every market (plain shuffle p 0.0004).
  - Without VA outside care, it is 0.304 a year (p 0.011).
  - Without all of VA, it is 0.212 (p 0.064).
  - Without the lead pair's top 5 markets, it is −0.096 (p 0.78).
- **The lead rise of 3.922 points.**
  - Without VA outside care, it is 1.891.
  - Without the top 5, it is −2.481.
- **FY2022.** The share falls from 50.64% to 46.21% without VA outside care.
- **Firms as recorded.** The trend is 0.543 with every market and 0.142 without VA outside care (p 0.16).

## Does the picture change when every market counts once?

Yes. Counted by markets, the rise is broad (p35_equal_weight.csv).

- **Lines rising and falling.** 47.28% of lines rose by 500 points and 27.88% fell. By dollars, 27.24% rose and 21.32% fell. Leaving out any of the large markets moves the count by less than 0.4 point.
- **The split with equal weights.** Among markets with at least $10 million in a window, equal weights give a lead rise of 4.166 points.
  - Markets changing gives +1.244 of it.
  - Markets appearing or ending gives +5.317.
  - Money moving gives −2.395.

## What happened in the markets that carry it?

Most of the top 10 of the lead pair moved onto one large contract or a new program (p35_top_markets.csv).

- **VA outside care.** Its dollars went from $2.04 billion to $20.14 billion. TriWest held 70.63% of the late window, and one umbrella contract held 70.04%.
- **USAID's R414.** Chemonics held 68.35% through the Global Health Supply Chain order, first seen in FY2015. That order alone carried 42.57% of the market.
- **DOE's M199.** This is the top market by the whole change. It grew from $3.67 billion to $32.03 billion, led by Honeywell's Sandia contract, first seen in FY2017.
- **VA drugs (6505).** It stayed with McKesson, at 96.00% and then 97.09%. Only 3.70% of its late dollars sat on umbrella contracts that started after the early window, so it grew on old vehicles.
- **The "new program" flag.** It fires in all 10 markets, because each order counts as its own award. The share on new umbrella contracts is the better guide, and it runs from 3.70% to 99.89%.

## Which kinds of markets lean up and which lean down?

By count, almost every kind leans up, and few lean down beyond chance (p35_groups.csv, 1,000 shuffles, Benjamini-Hochberg q below 0.05).

- **Lead pair.** 60 of 103 kinds of purchase and 14 of 20 NAICS sectors had more markets rising than falling beyond chance. All four size quarters and all three contract types did as well.
  - The widest gaps were in competed 50% to 90% (35.0 points), one offer 10% to 30% (36.3), 10 or more firms at the start (31.4) and offices of physicians (30.7).
- **Leaning down.** Only markets that started with one firm, which can only fall (gap −29.5 points, q 0.005).
- **FY2021 to FY2022 against FY2024 to FY2025.** The lean is weaker: 7 of 110 kinds and 8 of 20 sectors pass.

## Which shapes are common?

These are the 6,853 markets with all nine years from FY2012 to FY2020 scored (p35_shapes.csv).

| Shape | Markets | Share of dollars |
|---|---|---|
| Spike and return | 3,437 | 17.30% |
| Flat or other | 2,079 | |
| One step up | 858 | 5.01% |
| One step down | 313 | 3.99% |
| Steady rise | 113 | 3.54% |
| Steady fall | 53 | |

- **Steps outnumber steady change.** Steps up are 7.6 times as common as steady rises, so concentration tends to jump when a contract changes hands.
- **By industry.** Steps up carry 39.92% of dollars in residential property management and 28.53% in electric power. Steady rises carry 43.96% in offices of physicians.
- **The k-means check** (p35_shapes_kmeans.csv). The clusters sort by direction, and with 5 or 6 clusters the most-rising cluster's most common shape is one step up. Spikes appear in every cluster, so that rule is broad.

## Do firm counts move together within an industry?

Yes, and in one direction (p35_firm_counts.csv).

- **All markets.** Of 14,016 markets, 50.25% lost a quarter or more of their firms between the lead windows, and 20.93% gained a quarter or more. The median fell from 6 firms to 4.
- **Every sector with 100 or more markets** lost firms in 42% to 65% of its markets.
  - The steepest were offices of physicians (65.48%) and pharmaceutical and other manufacturing (58.28%).
  - Among kinds of purchase, IT services (D) fell least, at 35.5%.

## Which firms gained across several markets?

1,009 firms raised their share by 20 points or more in three or more markets (p35_cross_market_firms.csv).

- **Most markets:** Johnson Controls (68), Siemens (47) and General Dynamics (42).
- **Most late dollars in those markets:** Leidos, $6.47 billion over 36 markets, led by VA's Q403.
- **Placeholder IDs.** A few entries are placeholders and not firms, such as Foreign Awardees (Undisclosed).
- **Mostly small markets.** For most of these firms the gains sit in small markets.

## In short

Counted by markets, concentration rose broadly. More markets rose than fell in nearly every kind, industry and size, and firm counts fell in half of all markets. Counted by dollars, the rise in the civilian share is the story of a few markets, led by VA outside care, USAID's R414 and DOE's M199. Without the five largest, the 18-year trend is flat.
