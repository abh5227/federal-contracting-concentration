# Edit log: from the raw award rows to the headline numbers

The first headline is the civilian share of dollars in markets whose HHI is above 2,500, by fiscal year. Under the fourth family key it is 54.59% in FY2025 and 38.53% in FY2012. Each step below is one rule or fix, in the order the code applies them: what changed, why, the rows and dollars it touched, and the headline before and after. "Not measured" means no results file holds the figure for that step alone.

Steps 29 to 34 walk to the one-bid headline, and steps 35 to 41 to the kept-the-work headline.

The full lines and the figures with DOE's site contracts set aside are in reports/exploration/edit_log.csv.

| Step | What | FY2025 before | FY2025 after |
|---:|---|---:|---:|
| 1 | Markets, dollars and concentration | not measured | not measured |
| 2 | Which rows count | not measured | not measured |
| 3 | Civilian markets only | not measured | not measured |
| 4 | Sellers as recorded | not measured | 50.49 |
| 5 | Gap years take the surrounding parent (R3) | measured with step 9 | measured with step 9 |
| 6 | One seller per own ID per year (R2) | measured with step 9 | measured with step 9 |
| 7 | The merge list (R1) | measured with step 9 | measured with step 9 |
| 8 | Award pieces (R5) | measured with step 9 | measured with step 9 |
| 9 | The firm rules together (rules without R4) | 50.49 | 54.80 |
| 10 | Markets joined across the FY2021 code change, VA outside care as one market (Part 35's main version) | 54.80 | 52.35 |
| 11 | Company families (Part 55), without mid-year handovers | 52.35 | 55.31 |
| 12 | Mid-year handovers (R2) | 55.31 | 55.32 |
| 13 | Handovers dated by the deal (R2d) | 55.32 | 55.31 |
| 14 | Second family key, joins (Part 57) | 55.31 | 55.31 |
| 15 | Second family key, moves need evidence (Part 57) | 55.31 | 48.35 |
| 16 | Third family key, without (d) (Part 58) | 48.35 | 54.50 |
| 17 | Third family key (Part 58) | 54.50 | 54.50 |
| 18 | Fourth family key, step (a): Deal years | 54.50 | 54.50 |
| 19 | Fourth family key, step (b): The 83 review answers | 54.50 | 54.50 |
| 20 | Fourth family key, step (c): Other dated events | 54.50 | 54.50 |
| 21 | Fourth family key, step (d): The 29 shared-contact verdicts | 54.50 | 54.50 |
| 22 | Fourth family key, step (e): Two random draws of held moves | 54.50 | 54.50 |
| 23 | Fourth family key, step (f): Held moves to FY2023 accepted | 54.50 | 54.50 |
| 24 | Fourth family key, step (g): The same-name rule kept | 54.50 | 54.50 |
| 25 | Fourth family key, step (h): Joint ventures as one seller | 54.50 | 54.50 |
| 26 | Fourth family key, step (i): Who counts as a seller | 54.50 | 54.59 |
| 27 | Fourth family key, step (j): Routine fixes | 54.59 | 54.59 |
| 28 | Fourth family key, step (k): Names by year | 54.59 | 54.59 |

## 1. Markets, dollars and concentration

**What changed.** A market is an awarding agency and a product or service code in one fiscal year. A row's dollars are its obligation as recorded. Concentration is the HHI over the sellers with positive net dollars in the market.

**Why.** The study's definitions, set before any results.

**Rows and net touched.** every row; nothing removed.

**FY2025.** not measured before, not measured after.

Source: not measured.

## 2. Which rows count

**What changed.** Each reversal pair keeps its net on its first row and its second row counts as zero. The two US Mint rows, the rows to MISCELLANEOUS FOREIGN AWARDEES and the rows with no vendor ID are left out.

**Why.** The team's proposed handling of reversals and unusable rows.

**Rows and net touched.** 88,753,968 award rows FY2008 to FY2025 with $10,507.67B net; 87,778,574 rows with $10,446.45B kept; 975,394 rows and $61.22B net left out.

**FY2025.** not measured before, not measured after.

Source: row counts from the kept-row table; the share before this step was not measured.

## 3. Civilian markets only

**What changed.** The headline counts only markets of agencies other than the Department of Defense (agency code 097). A blank agency code counts as civilian.

**Why.** The study's scope is civilian buying.

**Rows and net touched.** 32,198,935 kept civilian rows with $3,749.10B net (FY2025: 2,128,720 rows, $301.15B).

**FY2025.** not measured before, not measured after.

Source: row counts from the kept-row table.

## 4. Sellers as recorded

**What changed.** Each row's seller is its recorded parent ID, or its own ID when the parent is blank. The headline figure is the share of civilian dollars in markets with HHI above 2,500.

**Why.** The starting measure, before any firm rule.

**Rows and net touched.** every kept civilian row.

**FY2025.** not measured before, 50.49 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| after | 41.48 | 42.41 | 37.83 | 39.42 | 40.31 | 45.28 | 42.53 | 45.67 | 44.67 | 49.01 | 53.30 | 50.13 | 42.76 | 50.49 |

Source: p22_share_without_r4.csv, share_r0_pct (product codes as recorded).

## 5. Gap years take the surrounding parent (R3)

**What changed.** For each own ID, its years with rows are taken in order. A year is a gap when none of its rows has a parent ID that is filled and differs from the own ID. A year with such rows has the parent among them holding most net, ties to the lower ID. A run of gap years takes the parent of the nearest year before and of the nearest year after, when those two are the same. A run at either end of the own ID's years has no such pair and stays.

**Why.** Part of the firm rules adopted for the main results (run_firm_rule: the rules without R4).

**Rows and net touched.** not measured one rule at a time.

**FY2025.** measured with step 9 before, measured with step 9 after.

Source: measured together at the next step.

## 6. One seller per own ID per year (R2)

**What changed.** An own ID under more than one VENDOR in a fiscal year counts that whole year, in all agencies, under the VENDOR holding most of its net that year, ties to the lower ID.

**Why.** Part of the firm rules adopted for the main results (run_firm_rule: the rules without R4).

**Rows and net touched.** not measured one rule at a time.

**FY2025.** measured with step 9 before, measured with step 9 after.

Source: measured together at the next step.

## 7. The merge list (R1)

**What changed.** The lines of p1_merge_list.csv, all of them, year by year, as src/decision_evidence.py applies its 'all merges' set: within a year, IDs joined by any chain of lines become one firm, whose ID is the one with the largest net that year. R1 alone must give the civilian shares of p1_merge_effect_by_year.csv.

**Why.** Part of the firm rules adopted for the main results (run_firm_rule: the rules without R4).

**Rows and net touched.** not measured one rule at a time.

**FY2025.** measured with step 9 before, measured with step 9 after.

Source: measured together at the next step.

## 8. Award pieces (R5)

**What changed.** The one-firm count of main_vendor, except that an award's kept rows, in the order of trace_rows(), start a new piece at each row with action_type_code in ('J', 'P') whose previous kept row has neither code. Each piece counts under the vendor with the largest net on that piece, ties to the lower ID. The same code with no pieces must give the baseline.

**Why.** Part of the firm rules adopted for the main results (run_firm_rule: the rules without R4).

**Rows and net touched.** not measured one rule at a time.

**FY2025.** measured with step 9 before, measured with step 9 after.

Source: measured together at the next step.

## 9. The firm rules together (rules without R4)

**What changed.** R3, R2, R1 and R5 applied in that order, each to the labels the one before left. R4, which joins IDs at name-change actions, is not used: it put Lockheed Martin and Leidos under one firm.

**Why.** The team's choice of firm rule for the main results.

**Rows and net touched.** not measured.

**FY2025.** 50.49 before, 54.80 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 41.48 | 42.41 | 37.83 | 39.42 | 40.31 | 45.28 | 42.53 | 45.67 | 44.67 | 49.01 | 53.30 | 50.13 | 42.76 | 50.49 |
| after | 41.52 | 42.46 | 37.83 | 39.99 | 41.20 | 44.47 | 43.13 | 45.07 | 44.57 | 49.16 | 53.39 | 48.96 | 48.74 | 54.80 |

Source: p22_share_without_r4.csv, share_rules_without_r4_pct (product codes as recorded).

## 10. Markets joined across the FY2021 code change, VA outside care as one market (Part 35's main version)

**What changed.** Product codes that the October 2021 manual's official crosswalk pairs are one market across the code change. VA's outside-care codes are one market.

**Why.** Without the crosswalk, a code renumbered in FY2021 would look like a market ending and another starting.

**Rows and net touched.** not measured one rule at a time.

**FY2025.** 54.80 before, 52.35 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 41.52 | 42.46 | 37.83 | 39.99 | 41.20 | 44.47 | 43.13 | 45.07 | 44.57 | 49.16 | 53.39 | 48.96 | 48.74 | 54.80 |
| after | 37.95 | 39.89 | 35.19 | 36.53 | 38.84 | 41.63 | 40.33 | 41.70 | 42.41 | 46.40 | 50.64 | 46.80 | 46.53 | 52.35 |

Source: p55_results.csv, rules without R4.

## 11. Company families (Part 55), without mid-year handovers

**What changed.** Labels are joined into company families: renames, internal moves, shared vendor IDs with name or filing evidence, and confirmed deals from the deal's year.

**Why.** A firm's units should count as one seller in a market.

**Rows and net touched.** not measured.

**FY2025.** 52.35 before, 55.31 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 37.95 | 39.89 | 35.19 | 36.53 | 38.84 | 41.63 | 40.33 | 41.70 | 42.41 | 46.40 | 50.64 | 46.80 | 46.53 | 52.35 |
| after | 38.00 | 39.94 | 35.21 | 36.70 | 37.86 | 42.54 | 40.05 | 41.80 | 42.57 | 46.48 | 51.02 | 48.26 | 47.76 | 55.31 |

Source: p55_results.csv.

## 12. Mid-year handovers (R2)

**What changed.** R2 acts only where an own ID carries two labels in one fiscal year, that is a mid-year handover. The dollars it relabels in the main results are the civilian rows whose main R5 piece firm differs from their R5 piece firm without R2, by year, with the part on awards that also have a J or P handover that year. A market (Part 35's main version) has its leader changed by R2 when the firm with the most net that year differs between the main pieces and the pieces without R2.

**Why.** An own ID that changes owner mid-year counts under the owner holding most of its net that year.

**Rows and net touched.** not measured.

**FY2025.** 55.31 before, 55.32 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.00 | 39.94 | 35.21 | 36.70 | 37.86 | 42.54 | 40.05 | 41.80 | 42.57 | 46.48 | 51.02 | 48.26 | 47.76 | 55.31 |
| after | 38.04 | 39.96 | 35.28 | 36.76 | 38.87 | 42.63 | 40.44 | 41.84 | 42.59 | 46.53 | 51.13 | 48.31 | 47.89 | 55.32 |

Source: p55_results.csv.

## 13. Handovers dated by the deal (R2d)

**What changed.** A handover with a dated deal splits the year at the deal's date instead of giving the whole year to one owner.

**Why.** Dated deals say when the owner changed.

**Rows and net touched.** not measured.

**FY2025.** 55.32 before, 55.31 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.04 | 39.96 | 35.28 | 36.76 | 38.87 | 42.63 | 40.44 | 41.84 | 42.59 | 46.53 | 51.13 | 48.31 | 47.89 | 55.32 |
| after | 38.00 | 39.95 | 35.21 | 36.71 | 37.87 | 42.56 | 40.05 | 41.81 | 42.58 | 46.50 | 51.11 | 48.27 | 47.77 | 55.31 |

Source: p55_results.csv.

## 14. Second family key, joins (Part 57)

**What changed.** Raytheon's and United Technologies' labels are joined from the merger. A rename that rests on a shared first word joins two codes only with a second piece of evidence.

**Why.** A first word alone joined unrelated firms.

**Rows and net touched.** not measured.

**FY2025.** 55.31 before, 55.31 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.00 | 39.95 | 35.21 | 36.71 | 37.87 | 42.56 | 40.05 | 41.81 | 42.58 | 46.50 | 51.11 | 48.27 | 47.77 | 55.31 |
| after | 38.00 | 39.95 | 35.21 | 36.71 | 37.87 | 42.56 | 40.05 | 41.81 | 42.58 | 46.50 | 51.11 | 48.27 | 47.77 | 55.31 |

Source: p57_results.csv.

## 15. Second family key, moves need evidence (Part 57)

**What changed.** An own ID's lasting move to another family counts only with evidence (a filing, GLEIF, a dated deal); without it the own ID stays in its old family.

**Why.** Unexplained moves of own IDs between families changed market leaders with no deal behind them.

**Rows and net touched.** 37,005 lasting moves held without evidence; 638 kept by GLEIF, 121 by Exhibit 21, 75 by a dated deal.

**FY2025.** 55.31 before, 48.35 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.00 | 39.95 | 35.21 | 36.71 | 37.87 | 42.56 | 40.05 | 41.81 | 42.58 | 46.50 | 51.11 | 48.27 | 47.77 | 55.31 |
| after | 38.04 | 39.96 | 35.28 | 36.76 | 38.13 | 41.81 | 39.55 | 41.02 | 37.01 | 40.62 | 45.59 | 43.27 | 42.47 | 48.35 |

Source: p57_results.csv.

## 16. Third family key, without (d) (Part 58)

**What changed.** Decisions 11 and 12 count as verdicts. A held move at a DOE site counts with DOE's lists. Two codes with the same name (Decision 14) count as one company in joins and moves.

**Why.** Decisions 11, 12 and 14.

**Rows and net touched.** 13,314 moves kept by the same name; 23,613 still held.

**FY2025.** 48.35 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.04 | 39.96 | 35.28 | 36.76 | 38.13 | 41.81 | 39.55 | 41.02 | 37.01 | 40.62 | 45.59 | 43.27 | 42.47 | 48.35 |
| after | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.80 | 39.54 | 41.04 | 41.81 | 45.81 | 50.93 | 48.26 | 47.86 | 54.50 |

Source: p58_results.csv.

## 17. Third family key (Part 58)

**What changed.** Part 54's joins that rest on a shared first word alone need a second piece of evidence.

**Why.** The same reason as Part 57's renames.

**Rows and net touched.** 23,631 moves still held.

**FY2025.** 54.50 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.80 | 39.54 | 41.04 | 41.81 | 45.81 | 50.93 | 48.26 | 47.86 | 54.50 |
| after | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.80 | 39.54 | 41.04 | 41.81 | 45.81 | 50.93 | 48.26 | 47.86 | 54.50 |

Source: p58_results.csv.

## 18. Fourth family key, step (a): Deal years

**What changed.** A dated deal or event puts the whole fiscal year with the owner holding most of that year's net: the new owner starts the next fiscal year when most of the year's net came before the date. With no net that year, a deal closed by 31 March counts that year. A date given by month only counts as the 15th.

**Why.** Decision 18 (page D01) of the review decisions of 29 November 2026.

**Rows and net touched.** 37 own-ID years change family, with $2.30B civilian net; $3.85B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.50 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.80 | 39.54 | 41.04 | 41.81 | 45.81 | 50.93 | 48.26 | 47.86 | 54.50 |
| after | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.80 | 39.70 | 41.04 | 41.81 | 45.84 | 50.93 | 48.26 | 47.86 | 54.50 |

Source: p60_results.csv, p60_edit_log_steps.csv.

## 19. Fourth family key, step (b): The 83 review answers

**What changed.** Each answer's owners, sellers, dates and timelines are applied in full. Answers that the owner is another unit's owner, or a reversed parent, put the unit with the other side. Joint ventures go to step (h).

**Why.** Decision 6 (a team verdict with a source counts as evidence of a move) and the team's 83 review answers of 29 November 2026.

**Rows and net touched.** 1,001 own-ID years change family, with $109.99B civilian net; $109.99B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.50 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.80 | 39.70 | 41.04 | 41.81 | 45.84 | 50.93 | 48.26 | 47.86 | 54.50 |
| after | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.85 | 39.70 | 41.04 | 41.80 | 45.82 | 50.87 | 48.26 | 47.86 | 54.50 |

Source: p60_results.csv, p60_edit_log_steps.csv.

## 20. Fourth family key, step (c): Other dated events

**What changed.** Vista Outdoor's units form their own family from the 9 February 2015 spin-off, the Kinetic Group goes to CSG on 27 November 2024 and Revelyst to SVP in January 2025. Danaher and Beckman Coulter (30 June 2011), bioMerieux and BioFire (16 January 2014) and Roche and GenMark (22 April 2021) are joined. A held move into a firm that a later confirmed deal sold is accepted, so HP Enterprise Services no longer stays with HP Inc. in FY2021.

**Why.** Team verdicts with the deal dates; the confirmed-deal fix answers why the Veritas deal did not move HP Enterprise Services.

**Rows and net touched.** 215 own-ID years change family, with $5.72B civilian net; $6.08B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.50 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.85 | 39.70 | 41.04 | 41.80 | 45.82 | 50.87 | 48.26 | 47.86 | 54.50 |
| after | 38.04 | 39.96 | 35.24 | 36.75 | 38.13 | 41.85 | 39.70 | 41.11 | 41.80 | 45.82 | 50.87 | 48.26 | 47.86 | 54.50 |

Source: p60_results.csv, p60_edit_log_steps.csv.

## 21. Fourth family key, step (d): The 29 shared-contact verdicts

**What changed.** Same company: the two families are joined. Real, dated: the units move at the dates given. Not real: nothing moves. Joint ventures go to step (h). Can't tell: held.

**Why.** Decision 49 (page D32) of the review decisions of 29 November 2026.

**Rows and net touched.** 425 own-ID years change family, with $8.75B civilian net; $9.14B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.50 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.04 | 39.96 | 35.24 | 36.75 | 38.13 | 41.85 | 39.70 | 41.11 | 41.80 | 45.82 | 50.87 | 48.26 | 47.86 | 54.50 |
| after | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.85 | 39.70 | 41.11 | 41.80 | 45.82 | 50.87 | 48.26 | 47.86 | 54.50 |

Source: p60_results.csv, p60_edit_log_steps.csv.

## 22. Fourth family key, step (e): Two random draws of held moves

**What changed.** Real moves are accepted, at the earlier date where the reason gives one; same-company cases are joined; moves found not real are refused.

**Why.** Decisions 21 and 44 (pages D04 and D27) of the review decisions of 29 November 2026.

**Rows and net touched.** 283 own-ID years change family, with $18.12B civilian net; $18.39B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.50 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.85 | 39.70 | 41.11 | 41.80 | 45.82 | 50.87 | 48.26 | 47.86 | 54.50 |
| after | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.85 | 39.70 | 41.11 | 41.80 | 45.82 | 50.87 | 48.26 | 47.86 | 54.50 |

Source: p60_results.csv, p60_edit_log_steps.csv.

## 23. Fourth family key, step (f): Held moves to FY2023 accepted

**What changed.** A move still held for want of evidence and dated FY2023 or earlier is accepted unless a verdict refused it. Moves in FY2024 and FY2025 stay held. An own ID that lists itself as its own parent in FY2024 or FY2025 does not move without a dated sale.

**Why.** Decisions 44 and 47 (pages D27 and D30) and Decision 43 item 3 (page D26).

**Rows and net touched.** 46,300 own-ID years change family, with $86.93B civilian net; $93.71B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.50 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.04 | 39.96 | 35.24 | 36.76 | 38.13 | 41.85 | 39.70 | 41.11 | 41.80 | 45.82 | 50.87 | 48.26 | 47.86 | 54.50 |
| after | 38.00 | 39.95 | 35.21 | 36.76 | 38.09 | 41.84 | 39.74 | 41.12 | 41.86 | 45.82 | 50.89 | 48.27 | 47.88 | 54.50 |

Source: p60_results.csv, p60_edit_log_steps.csv.

## 24. Fourth family key, step (g): The same-name rule kept

**What changed.** Two codes with the same name stay one company, as before; the 25 largest same-name moves whose two codes are in different states are listed for checking (p60_same_name_states.csv).

**Why.** Decision 20 (page D03).

**Rows and net touched.** nothing in the key changes.

**FY2025.** 54.50 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.00 | 39.95 | 35.21 | 36.76 | 38.09 | 41.84 | 39.74 | 41.12 | 41.86 | 45.82 | 50.89 | 48.27 | 47.88 | 54.50 |
| after | 38.00 | 39.95 | 35.21 | 36.76 | 38.09 | 41.84 | 39.74 | 41.12 | 41.86 | 45.82 | 50.89 | 48.27 | 47.88 | 54.50 |

Source: p60_results.csv.

## 25. Fourth family key, step (h): Joint ventures as one seller

**What changed.** 32 joint ventures (from DOE's partner list, the review answers, the verdicts and DOE's site lists) are each one seller in their markets, apart from their partners. For company questions their dollars are split evenly among the partners.

**Why.** Decisions 38, 40 and 22 (pages D21, D23 and D05).

**Rows and net touched.** 149 own-ID years change family, with $53.87B civilian net; $54.20B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.50 before, 54.50 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.00 | 39.95 | 35.21 | 36.76 | 38.09 | 41.84 | 39.74 | 41.12 | 41.86 | 45.82 | 50.89 | 48.27 | 47.88 | 54.50 |
| after | 38.00 | 39.95 | 35.21 | 36.58 | 38.09 | 41.84 | 39.74 | 41.12 | 41.86 | 45.82 | 50.89 | 48.27 | 47.88 | 54.50 |

Source: p60_results.csv, p60_edit_log_steps.csv.

## 26. Fourth family key, step (i): Who counts as a seller

**What changed.** Seven placeholder IDs (such as undisclosed domestic or foreign awardees) are out of the money. Government bodies are their own sellers: 743 families topped by a government code are broken into 4,610 bodies. FFRDC rows are flagged; the headline is also given without them.

**Why.** Decisions 19, 39, 23 and 29 (pages D02, D22, D06 and D12).

**Rows and net touched.** 25,651 own-ID years change family, with $57.76B civilian net; $58.19B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.50 before, 54.59 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.00 | 39.95 | 35.21 | 36.58 | 38.09 | 41.84 | 39.74 | 41.12 | 41.86 | 45.82 | 50.89 | 48.27 | 47.88 | 54.50 |
| after | 38.53 | 39.39 | 34.84 | 37.38 | 38.25 | 42.44 | 39.74 | 41.06 | 41.85 | 45.82 | 50.92 | 48.40 | 47.98 | 54.59 |

Source: p60_results.csv, p60_edit_log_steps.csv.

## 27. Fourth family key, step (j): Routine fixes

**What changed.** Same-day events are ordered by piece number and own-ID years by a fixed sort; 3,517 held moves with no dollars at stake are labelled no effect.

**Why.** Decision 35 item 1 and Decision 43 item 1 (pages D18 and D26).

**Rows and net touched.** 0 own-ID years change family, with $0.00B civilian net; $0.00B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.59 before, 54.59 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.53 | 39.39 | 34.84 | 37.38 | 38.25 | 42.44 | 39.74 | 41.06 | 41.85 | 45.82 | 50.92 | 48.40 | 47.98 | 54.59 |
| after | 38.53 | 39.39 | 34.84 | 37.38 | 38.25 | 42.44 | 39.74 | 41.06 | 41.85 | 45.82 | 50.92 | 48.40 | 47.98 | 54.59 |

Source: p60_results.csv, p60_edit_log_steps.csv.

## 28. Fourth family key, step (k): Names by year

**What changed.** Each family shows under the name its code carried that year.

**Why.** Rule 13.

**Rows and net touched.** 0 own-ID years change family, with $0.00B civilian net; $0.00B of civilian net FY2008 to FY2025 counts under a different seller (this includes dollars whose family only takes a new code).

**FY2025.** 54.59 before, 54.59 after.

| | FY12 | FY13 | FY14 | FY15 | FY16 | FY17 | FY18 | FY19 | FY20 | FY21 | FY22 | FY23 | FY24 | FY25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| before | 38.53 | 39.39 | 34.84 | 37.38 | 38.25 | 42.44 | 39.74 | 41.06 | 41.85 | 45.82 | 50.92 | 48.40 | 47.98 | 54.59 |
| after | 38.53 | 39.39 | 34.84 | 37.38 | 38.25 | 42.44 | 39.74 | 41.06 | 41.85 | 45.82 | 50.92 | 48.40 | 47.98 | 54.59 |

Source: p60_results.csv, p60_edit_log_steps.csv.

# Headline: one-bid share (line 1 FY2012-FY2017 by awards and by dollars; line 3 FY2018-FY2025 by dollars)

## 29. One-bid awards as B-025 counted them

**What changed.** Civilian new awards FY2012 to FY2025, one row per award. An award is one-bid when its recorded number of offers is 1; a share is of the awards, or the dollars, that have a count. 999 offers count as blank. A zero on a competed record takes its one-firm contract's count, or is blank. An order that repeats its multi-firm contract's count of 2 or more is a copy and counts as blank. A one-firm contract and its orders are one award with the contract's count; an order keeps its own count when its contract has none; a one-firm-type order with no parent row is its own award. Each award is dated by the year its contract was signed. The low bound counts every award without a count as not one-bid, the high bound as one-bid; the middle fills them at the FY2012-FY2017 rates of like awards, with the backtest's largest error as its margin.

**Why.** Decisions 16, 41, 26 and 42, 45, 51 and 59 (pages D35 to D42 for the lines: Decisions 52, 55 and 56). This step reproduces B-025: every figure it reported matched.

**Rows and net touched.** under Part 61's final rules (p61_rule_counts.csv): 999 offers on 541,610 awards ($2.68B) and on the parent of 860,507 orders ($169.04B); zeros on 1,471 competed records ($3.15B), 19 of them under multi-firm contracts and listed in p61_zero_offer_multi.csv; 1,651,240 copied counts blank ($61.09B); 7,446,367 rows rolled into one-firm contract awards ($799.06B); 709,312 one-firm orders keep their own count ($37.62B); 2,416 one-firm-type orders with no parent row ($0.68B).

**Before.** not measured.

**After.** line 1, FY2012-FY2017: 61.57% by awards, 27.52% by dollars; line 3, FY2018-FY2025 by dollars: 33.21% known only, bounds 32.31-35.02%, middle 33.15% (margin 1.74 points).

Source: p61_one_bid_lines.csv, p61_rule_counts.csv.

## 30. NASA's 500 and 430 offers count as blank

**What changed.** At NASA's Shared Services Center, 500 offers (FY2012-FY2025) and 430 (FY2012-FY2014) count as blank, on the award and on any order under it. They are the whole solicitation's count, mostly SBIR and STTR research awards, not the offers for the award.

**Why.** Decision 24 (page D07). B-025 did not apply it.

**Rows and net touched.** 7,256 awards change ($2.89B): 7,254 change count ($2.89B), 0 change group ($0.00B), 1 change dollars by more than a cent ($0.000B moved).

**Before.** line 1, FY2012-FY2017: 61.57% by awards, 27.52% by dollars; line 3, FY2018-FY2025 by dollars: 33.21% known only, bounds 32.31-35.02%, middle 33.15% (margin 1.74 points).

**After.** line 1, FY2012-FY2017: 61.63% by awards, 27.54% by dollars; line 3, FY2018-FY2025 by dollars: 33.25% known only, bounds 32.31-35.15%, middle 33.17% (margin 1.74 points).

Source: p61_one_bid_lines.csv, p61_rule_counts.csv.

## 31. BPAs that are their own parent stop counting as orders

**What changed.** The 21,502 BPAs flagged as orders that find themselves as parent are stand-alone awards with their own counts, so their 15,878 copied counts (B-021's 7,601 single-award FSS orders among them) leave the copied set; each is joined to its real parent schedule by parent PIID where it is found (10,097). The contract type reads ptype, then parent_idv_type; the 1,205 copies under blank-type contracts stay blank.

**Why.** B-021 and B-022's routine items (B-022 questions 5, 6 and 8).

**Rows and net touched.** 13,231 awards change ($0.20B): 7,142 change count ($0.09B), 7,251 change group ($0.09B), 0 change dollars by more than a cent ($0.000B moved); 2,990 awards appear and 2,990 go, as BPAs leave one-firm contract units and count on their own.

**Before.** line 1, FY2012-FY2017: 61.63% by awards, 27.54% by dollars; line 3, FY2018-FY2025 by dollars: 33.25% known only, bounds 32.31-35.15%, middle 33.17% (margin 1.74 points).

**After.** line 1, FY2012-FY2017: 61.54% by awards, 27.54% by dollars; line 3, FY2018-FY2025 by dollars: 33.25% known only, bounds 32.31-35.15%, middle 33.17% (margin 1.74 points).

Source: p61_one_bid_lines.csv, p61_rule_counts.csv.

## 32. Order year

**What changed.** Each award counts in its own base fiscal year, and a one-firm contract's orders count in the years they are placed, each year's orders one award with the contract's count. Signing year stays as the check row.

**Why.** Decision 62 (page D45).

**Rows and net touched.** 52,064 one-firm contracts have orders outside their signing year: $620.80B move to the years placed.

**Before.** line 1, FY2012-FY2017: 61.54% by awards, 27.54% by dollars; line 3, FY2018-FY2025 by dollars: 33.25% known only, bounds 32.31-35.15%, middle 33.17% (margin 1.74 points).

**After.** line 1, FY2012-FY2017: 61.49% by awards, 28.4% by dollars; line 3, FY2018-FY2025 by dollars: 32.42% known only, bounds 31.56-34.22%, middle 32.37% (margin 1.73 points).

Source: p61_one_bid_lines.csv.

## 33. A contract's own row takes its count

**What changed.** Under order year, a contract's own row takes its contract's count in a year when none of its orders does.

**Why.** Decision 63 (page D46).

**Rows and net touched.** 8,492 contract-years ($20.06B) whose only row that year is the contract's own take its count.

**Before.** line 1, FY2012-FY2017: 61.49% by awards, 28.4% by dollars; line 3, FY2018-FY2025 by dollars: 32.42% known only, bounds 31.56-34.22%, middle 32.37% (margin 1.73 points).

**After.** line 1, FY2012-FY2017: 61.48% by awards, 28.33% by dollars; line 3, FY2018-FY2025 by dollars: 32.42% known only, bounds 31.56-34.22%, middle 32.37% (margin 1.67 points).

Source: p61_one_bid_lines.csv.

## 34. Pooled rows count a contract once a year

**What changed.** A pooled row counts a one-firm contract once for each year it has orders, so pooled rows add up from the yearly rows. Dollars do not change; only the counts by awards do.

**Why.** Decision 64 (page D47).

**Rows and net touched.** FY2012-FY2017: 3,195,402 awards counted once per period become 3,243,357 contract-years and awards; FY2018-FY2025: 4,745,462 awards counted once per period become 4,822,248 contract-years and awards.

**Before.** line 1, FY2012-FY2017: 61.48% by awards, 28.33% by dollars; line 3, FY2018-FY2025 by dollars: 32.42% known only, bounds 31.56-34.22%, middle 32.37% (margin 1.67 points).

**After.** line 1, FY2012-FY2017: 61.14% by awards, 28.33% by dollars; line 3, FY2018-FY2025 by dollars: 32.42% known only, bounds 31.56-34.22%, middle 32.37% (margin 1.67 points).

Source: p61_one_bid_lines.csv.

# Headline: kept the work, projects left out (with services, supplies, repeat winners and lock-ins)

## 35. Kept the work as B-016 measured it, on the third family key

**What changed.** A new civilian award FY2012-FY2025 is kept when the same firm and agency hold an older award in the same crosswalk group that ends near the new award's start. Small awards, required sources, federal sellers and placeholder vendors are left out (R1-R4); other governments are a group of their own. The older award's run must be 12 months or more (R6). The share is of dollars. Construction projects are left out of the lead line: a project is a one-off with no earlier contract for the same building or road, so it would never be paired and every project dollar would count as not kept, which mixes 'the incumbent lost' with 'there was no incumbent'. Projects are measured by repeat winners instead (3 or more projects for one office, code and firm within 3 years). Lock-ins are kept pairs whose new award had one offer or was not competed. With B-022's full roll-up on the same key: kept the work, projects left out: 44.83% (services 38.67%, supplies 66.46%); repeat winners 36.3% of $122.72B in projects.

**Why.** B-016's method, Decision 28 (page D11) for projects. The figures are B-016's as it printed them (B-016 report); B-022's full roll-up on the same key printed 44.83% (services 38.67%) and repeat winners 36.3%.

**Rows and net touched.** civilian new awards FY2012-FY2025 that pass R1-R4.

**Before.** not measured.

**After.** kept the work, projects left out: 46.21% (services 42.27%, supplies 60.33%); repeat winners 38.9% of $122.7B in projects; lock-ins $305.0B.

Source: B-016's and B-022's reports.

## 36. Fixed tie-breaks

**What changed.** B-016's pairing left two ties to the engine: which older award stands for an umbrella when several share an end date and a base date, and which two are kept when more than two older awards share a firm, agency, group and end date. Both now go to the earliest base date, then the smaller award ID, so every run picks the same older award.

**Why.** Decision 31 item 7 (page D14) and Andy's instruction in A-008: a figure that rests on the engine's order cannot be checked again.

**Rows and net touched.** 653,639 of 10,945,517 paired new awards have another older award than in B-016's run ($63.16B) and 0 are paired in one run only; 716 flip R6 ($0.017B: 0 now pass and 1 now fail); the pairs passing the filters are 276,071 ($1,057.580B) against B-016's 276,072 ($1,057.580B).

**Before.** kept the work, projects left out: 46.21% (services 42.27%, supplies 60.33%); repeat winners 38.9% of $122.7B in projects; lock-ins $305.0B.

**After.** kept the work, projects left out: 46.21% (services 42.27%, supplies 60.33%); repeat winners 38.9% of $122.72B in projects; lock-ins $304.96B.

Source: rules.json kept_tie_breaks_measured and kept_reproduction_measured, p62_kept_by_group.csv.

## 37. The fourth family key, with joint-venture partners

**What changed.** Firms are A-007's fourth family key. A win by any joint-venture partner's family counts as the same firm, and the older award is credited to its current owner.

**Why.** Decision 38 (page D21) and Decision 31 item 1 (page D14).

**Rows and net touched.** 1,167,112 new awards ($189.69B) change family; 175,002 ($71.79B) change older award or pairing: 18,092 gain a pair and 34,580 lose one.

**Before.** kept the work, projects left out: 46.21% (services 42.27%, supplies 60.33%); repeat winners 38.9% of $122.72B in projects; lock-ins $304.96B.

**After.** kept the work, projects left out: 47.44% (services 43.54%, supplies 61.47%); repeat winners 39.0% of $122.72B in projects; lock-ins $313.45B.

Source: p62_kept_by_group.csv, rules.json kept_step_1_measured.

## 38. Orders under one single-award contract are one award

**What changed.** Every new award that is an order under a single-award contract, with that contract, is one award; it is kept when its first member is.

**Why.** Decision 50 (page D33).

**Rows and net touched.** 8,091,566 orders under single-award contracts ($803.21B) become 99,058 contract awards.

**Before.** kept the work, projects left out: 47.44% (services 43.54%, supplies 61.47%); repeat winners 39.0% of $122.72B in projects; lock-ins $313.45B.

**After.** kept the work, projects left out: 46.03% (services 40.12%, supplies 66.85%); repeat winners 36.4% of $122.72B in projects; lock-ins $313.45B.

Source: p62_kept_by_group.csv, rules.json kept_step_2_measured.

## 39. Any matching older award can pass R6

**What changed.** A pair passes R6 when any matching older award ran 12 months or more, not only the nearest.

**Why.** Decision 27 (page D10).

**Rows and net touched.** 217,095 pairs ($38.73B) whose nearest older award's run is under 12 months now pass R6, because another matching older award ran 12 months or more.

**Before.** kept the work, projects left out: 46.03% (services 40.12%, supplies 66.85%); repeat winners 36.4% of $122.72B in projects; lock-ins $313.45B.

**After.** kept the work, projects left out: 46.59% (services 40.41%, supplies 68.29%); repeat winners 36.4% of $122.72B in projects; lock-ins $318.00B.

Source: p62_kept_by_group.csv, rules.json kept_step_3_measured.

## 40. B-016's routine items

**What changed.** The distributor test is dropped; tied supplies whose code is in the narrow 36-code equipment list leave tied supplies, labelled 'a sign of a tie, not proof', with the large distributors set apart; the seasonal group follows the older award's run; only ceiling overruns inside the data are reported; tie-breaks are fixed; supply lock-ins are the supplies within the lock-in set.

**Why.** Decision 31 (page D14), Decisions 43 item 4, 53 and 57.

**Rows and net touched.** R2 without the distributor test: 1,209 new awards ($0.001B); seasonal by the older award's run: 243,298 new awards ($19.24B) change seasonal status; the 36 codes drop 184 tied pairs ($0.241B).

**Before.** kept the work, projects left out: 46.59% (services 40.41%, supplies 68.29%); repeat winners 36.4% of $122.72B in projects; lock-ins $318.00B.

**After.** kept the work, projects left out: 46.59% (services 40.39%, supplies 67.88%); repeat winners 36.4% of $122.72B in projects; lock-ins $318.00B.

Source: p62_kept_by_group.csv, p62_supply_lockins.csv, p62_tied_codes.csv, rules.json kept_step_4_measured.

## 41. State student-loan agencies count as firms

**What changed.** PHEAA, UHEAA and the like come out of the other-government group and count as firms.

**Why.** Decision 29 (page D12).

**Rows and net touched.** 42 new awards ($1.83B) leave R3b: PENNSLYVANIA HIGHER EDUCATION ASSISTANCE AGENCY (30, $1,754.4M); UTAH HIGHER EDUCATION ASSISTANCE AUTHORITY (12, $74.6M).

**Before.** kept the work, projects left out: 46.59% (services 40.39%, supplies 67.88%); repeat winners 36.4% of $122.72B in projects; lock-ins $318.00B.

**After.** kept the work, projects left out: 46.59% (services 40.34%, supplies 67.88%); repeat winners 36.4% of $122.72B in projects; lock-ins $318.00B.

Source: p62_kept_by_group.csv, rules.json kept_step_5_measured.
