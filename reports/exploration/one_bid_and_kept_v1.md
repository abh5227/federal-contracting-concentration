# One-bid awards and kept the work, version 1

Civilian new awards, FY2012 to FY2025. Each award is dated by the fiscal year its orders were placed. Shares are of awards, or of dollars, that have a recorded number of offers, unless a bound or estimate is named.

## One-bid awards

**The headline (line 1), FY2012-FY2017.** 61.1% of awards had a single offer. They held 28.3% of the dollars.

**The full line (line 3), FY2012-FY2025.** Line 3 isn't fully comparable with line 1 after FY2017, because more counts are missing in later years. By dollars:

| | Known counts only | Hard bounds | Middle estimate |
|---|---:|---:|---:|
| FY2012-FY2017 | 28.3% | 27.5% to 30.4% | 28.6% |
| FY2018-FY2025 | 32.4% | 31.6% to 34.2% | 32.4% ± 1.7 points |

The low bound counts every award without a count as not one-bid. The high bound counts every such award as one-bid. The middle estimate fills each missing count at the FY2012-FY2017 rate of similar awards: the same group, agency and product group. Filled at the FY2018-FY2025 rates instead, the later period's middle is 32.8%.

**The rise after FY2017, by dollars, holds whatever the missing counts are.** The two periods' hard bounds do not overlap: 30.4% at most before, against 31.6% at least after.

- That stays true under both tests of copied counts:
  - when an order's count of 1 copied from its contract is also treated as blank (27.5-30.4% against 31.6-34.2%);
  - when every copied count is read as recorded (27.5-27.9% against 31.6-31.9%).
- It also stays true when awards are dated by the contract's signing year (26.8-29.5% against 32.3-35.2%).
- With each year's 10 largest awards left out, it still holds, but only just: 33.0-36.8% against 36.9-40.3%.

By year the rise sits in FY2019 to FY2023, at 32.8% to 34.9%. FY2024 and FY2025 are back near the earlier level, at 27.9% and 28.6%.

By awards there is no such finding. The FY2018-FY2025 known share is 61.3%, close to the earlier 61.1%, and the bounds are wide and overlap: 51.9-67.0% before, against 38.4-75.7% after. A good part of that width is one cell: GSA's orders of non-powered hand tools (product code 5120), about 982,000 orders after FY2017, most without a count. Without them the bounds are 54.4-66.2% against 47.3-72.2%, which still overlap.

**One-firm contracts only (line 2), by dollars.** These are contracts with a single holder, each counted as one award with its orders.

- **Contracts and their orders:** 29.0% one-bid in FY2012-FY2017 ($222.3B), and 25.7% in FY2018-FY2025 ($576.8B).
- **Single orders that kept their own count,** because their contract has none: 73.3% ($16.1B) and 76.5% ($21.5B).
- **One-firm orders whose contract isn't in the data:** 73.1% ($0.6B) in FY2012-FY2017. In FY2018-FY2025 only 3 of 769 have a count, too few to read.

## What each rule does

- An offers count of 999 counts as blank. It is a filler, not a count.
- At NASA's Shared Services Center, counts of 500 (all years) and 430 (FY2012-FY2014) count as blank. They are the whole solicitation's count, mostly for small research awards. This affects 7,254 awards, $2.89B.
- A zero on a competed record takes its one-firm contract's count, or else is blank. 19 such awards under multi-firm contracts ($0.23B) stay blank and are listed for review.
- An order that repeats its multi-firm contract's count of 2 or more is a copy, so it counts as blank.
- A one-firm contract and its orders count as one award, with the contract's count. An order keeps its own count when the contract has none. An order whose contract isn't in the data counts on its own.
- 21,502 blanket purchase agreements that list themselves as their own parent are stand-alone awards, not orders.
- Each order counts in the year it was placed.
- A contract's own row takes the contract's count in a year when none of its orders has one.
- A pooled period counts a contract once for each year it has orders.

## Kept the work

**The lead number.** When an incumbent's contract comes up again, the same firm wins the new award for **46.6%** of the dollars, with construction projects left out.

- **Services:** 40.3%.
- **Supplies:** 67.9%.
- **Without FFRDC awards:** 46.5% (services 39.9%, supplies 67.9%).

A firm counts as the same when it is the same company family, or a joint-venture partner's family. The older award is credited to the company that owns it now. All orders under one single-award contract count as one award.

**Why construction is left out.** A construction project is usually a one-off: there is no earlier contract for the same building or road. Counting every project dollar as "not kept" would mix "the incumbent lost" with "there was no incumbent".

**Repeat winners in construction.** 36.4% of the $122.7B in project dollars went to firms that won 3 or more projects for the same office and kind of work within 3 years: 1,967 such runs. It is the same without FFRDCs.

The largest run, named as in its first year: B.L. HARBERT HOLDINGS L.L.C., 14 projects for one State Department office, $3.17B, FY2017-FY2025.

**Breaking runs at competitions,** as a check only: 44.2%. Here a run of contracts is cut wherever a link was competed with two or more offers.

**Lock-ins.** $318.0B of kept awards, 28.5% of the $1,117.6B that pass the filters, had one offer or were not competed. Without FFRDCs it is $288.7B. By the reason recorded:

| Reason | Dollars |
|---|---:|
| Competed, one offer | $115.2B |
| Only one source (uniqueness) | $79.0B |
| Other or blank | $41.6B |
| Essential research capability | $31.1B ($2.8B without FFRDCs) |
| Switching cost | $26.0B |
| Urgency | $23.7B |
| Brand name | $1.2B |

**Supply lock-ins** are $58.4B. Large distributors hold $3.9B of it.

| Category | Dollars |
|---|---:|
| Other supplies | $38.4B |
| Software licenses | $12.9B |
| Drugs and biologics | $3.9B |
| Consumables and parts tied to earlier equipment | $2.0B |
| Brand name or standardization | $1.1B |

The tied consumables and parts are a sign of a tie, not proof of one. Purchases in 36 equipment codes are left out of that category.

Source files: reports/exploration/p61_one_bid_lines.csv, p61_one_bid_tests.csv, p61_rule_counts.csv, p61_zero_offer_multi.csv, p62_kept_by_group.csv, p62_repeat_winners.csv, p62_lockins.csv, p62_supply_lockins.csv and p62_tied_codes.csv. The steps from the raw rows to each number are in reports/edit_log.md, steps 29 to 41.
