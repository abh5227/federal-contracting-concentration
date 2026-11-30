# DOE site codes, and code switches elsewhere

Much of the dollar rise in the lead pair comes from a DOE code switch. The markets themselves did not become more concentrated. NNSA filed its new contracts for its weapons sites under M1JZ instead of M181, M153 or Z181. M1JZ (pooled with M199 by the official crosswalk) holds a few very large contracts, so its HHI sits above 2,500. M181 holds many, so it sits near 1,250. Moving those dollars across codes added 4.140 points to the lead rise, all of it money moving.

Two other versions test this:
- **DOE's M codes as one market.** The lead rise falls from 3.922 points to 0.632, and the FY2025 share from 52.35% to 45.21%.
- **DOE's M codes left out.** The lead rise falls to 0.973 points.

In both versions the markets-changing piece stays near 2.7 to 3.0 points. Every figure below comes from the p43 tables.

## The M codes

DOE's M codes, FY2012 to FY2025 (p43_doe_m_codes.csv):

| Code and market | FY2012 | FY2016 | FY2020 | FY2025 |
|---|---|---|---|---|
| M1JZ, market M199 | $0.00 billion, 1 firm | $3.48 billion, HHI 5,138 | $11.91 billion, HHI 3,274 | $18.44 billion, HHI 2,905, 5 firms |
| M181 | $12.20 billion, HHI 1,246, 17 firms | $14.13 billion, HHI 1,264 | $9.21 billion, HHI 1,851 | $10.08 billion, HHI 2,039, 10 firms |
| M153 | $1.41 billion, HHI 4,141 | −$0.63 billion | $0.01 billion | $0.00 billion |
| M1HA, market M181 | | $0.56 billion | $2.19 billion | $4.29 billion |

## Which contracts moved, and when

Of the 30 largest DOE contracts in M codes, 10 show a code change, all at a new award to the same site (p43_doe_contracts.csv). Five of them move to a different market:

| Site | Year | Old contract's code | New contract's code |
|---|---|---|---|
| Y-12 and Pantex | FY2013 | M153 | M1JZ |
| Kansas City National Security Campus | FY2015 | M153 | M1JZ |
| Sandia National Laboratories | FY2017 | M181 | M1JZ |
| Nevada National Security Site | FY2017 | Z181 | M1JZ |
| Los Alamos National Laboratory | FY2018 | M181 | M1JZ |

The other five stay in the same market:
- **M181 to M1HA,** which the crosswalk pools: the Naval Nuclear Laboratory in FY2018, Brookhaven in FY2015 and Fermilab in FY2024.
- **The same code:** Kansas City in FY2010 and Y-12 and Pantex in FY2024.

No large contract changed code while it ran. Science laboratories such as Oak Ridge, Argonne, Berkeley and Idaho stayed in M181 throughout.

## The lead pair in three versions

From p43_doe_versions.csv, with FY2012 to FY2014 against FY2018 to FY2020 as the lead pair:

| Version | FY2025 share | Trend FY2008 to FY2025 | Lead change | Money moving | Markets changing |
|---|---|---|---|---|---|
| Part 35 main version | 52.35% | 0.688 a year | 3.922 | 0.614 | 2.675 |
| 1: DOE's M codes as one market | 45.21% | 0.422 a year | 0.632 | −2.662 | 2.662 |
| 2: DOE's M codes left out | 51.32% | 0.488 a year | 0.973 | −2.753 | 3.008 |

- **The top market changes.** In the main version, DOE's M199 market tops the lead pair's changes with 4.140 points. With the M codes pooled, VA outside care tops it with 3.095, then USAID's R414 with 0.915.
- **The pooled market's HHI.** DOE site operations as one market stays below 2,500, so its growth no longer counts toward the share.
- **The counts of rising lines barely move.** 47.28% rise and 27.88% fall in the main version, against 47.27% and 27.86% with the M codes pooled. So the switch moves dollars and leaves counts alone.

## Code switches elsewhere

Across civilian agencies, 18 code pairs moved at least $500 million of continuing work into a different market (p43_code_switches.csv), $15.95 billion in all. 16 of the 18 are new awards with the same firm and description at State and GSA, and 2 are single USAID awards:

- **USAID.** R799 to R499 carried $2.53 billion in FY2011, within one award.
- **State.** Guard and support contracts moved into S206 in FY2012 and into Y111 in FY2010. One new award can link to several older ones, so it can appear under several pairs.
- **GSA.** D399 to R499 carried $1.17 billion in FY2015. D399 and R499 to D314 carried $0.65 billion in FY2021.

None of these comes near DOE's switch in size or effect.
