# Enrichments 1 and 2 — result (12 December 2026)

Code: `src/enrich.py`. Unit-by-unit output: `output/fase2/unidades-enriquecidas.csv`.

## Enrichment 1 — EIA-923: from age to estimated hours

**Final method:** annual net generation by plant × prime mover (EIA-923 Page 1, NG fuel, year 2024) divided by the summer capacity of all the plant's NG GT/CT generators (EIA-860) × 8,760 hours = capacity factor. Equivalent hours per year = CF × 8,760; estimated accumulated EOH = hours/year × age. Coverage: 100% of units with CF assigned (6 units without a zone for lack of age or generation data).

**Discarded method, with the reason recorded:** EIA-923 Page 4 carries generation by generator, but covers only the sample of monthly respondents and uses another generator ID scheme (in the 860, "GT10"; in the 923, "1"). It matched 15% of units, all combined cycle: unacceptable bias. A single method at plant × prime mover level is less granular and more honest.

**The result that changes the reading of the fleet:**

| Criterion | Units |
|---|---|
| By age only (Z2/Z3) | 1,353 |
| By estimated hours — hot gas path tier (24,000 EOH or more) | 790 |
| By estimated hours — major overhaul tier (48,000 EOH or more) | 533 |
| Old on paper, below the 24k tier (leave the hours reading) | 781 (+3 without an hours estimate) |
| Young on paper, heavy in hours (enter the 24k tier) | 221 |
| In both zones (age and 24k EOH) | 569 |

Age alone overestimates the fleet in service decision, because most of the old fleet is peaking units that run little. And it hides 221 young units of heavy use (cogeneration and intermediate regime) that already accumulate 24,000 estimated hours or more. Zones by hours: H0 973, H1 238, H2 162, H3 533, no data 6.

**Method correction (14 Dec 2026):** the hours reading stopped using the single 32k EOH cut (the old count, 695 units and 32,198 MW, is retired: 32k is not a maintenance milestone). The current reading is in two tiers tied to the manufacturers' milestones: 24k EOH (hot gas path inspection), 790 units and 38,143 MW, and 48k EOH (major overhaul), 533 units and 23,594 MW. The H0-H3 bands remain in the base. Detail and justification in docs/service-window.md.

**Capacity factor cap (14 Dec 2026):** at cogeneration plants, the raw CF by plant × prime mover exceeds 100%, which is impossible. The published CF is capped at 1.0 and the unit is flagged in `cf_capped`: 43 units in the fleet, 42 in the milestone tiers (1,509 MW of nameplate; 39 with finite raw CF above 1, 1,224 MW, and 3 with zero summer capacity in the source, 285 MW). In these units EOH is a ceiling (age × 8,760), not a point estimate; the visible case is the ExxonMobil Baytown Refinery, with 6 GT turbines between 306,600 and 411,720 estimated EOH.

**Starts (14 Dec 2026):** equivalent hours count starts, and EIA does not publish starts; the hours-only criterion understates the wear of peaking units. The base flags the group in `peaker_flag`: 781 units in Z2/Z3 below 24k EOH, median of 175 h/year. Against the retired 32k cut, the same group would total 857 units with data (median 219 h/year) plus 3 without an estimate, 860 in total.

**Declared assumption:** the 2024 CF is treated as representative of the unit's life. Units usually run more when young, so the estimated EOH tends to be conservative for the older ones, except in units with `cf_capped`, where it is a ceiling. The estimate remains labelled ESTIMATE in all outputs.

## Enrichment 2 — EIA-860: announced retirement and owners

**Planned retirement:** 77 units (3,729 MW) have a retirement year announced in the source, concentrated in 2025 (15), 2026 (17), 2028 (10), 2030 (12), 2031 (10) and 2032 (8). It is the subset of the fleet with a public decision taken: immediate candidates for modernization, repowering or capture before exit.

**Owners:** the EIA-860 Owner file only lists generators with an owner distinct from the operator or with co-ownership; with no record, the base assumes owner = operator at 100%, with the basis recorded per unit (owner_basis field). With that rule:
- In **247 units** the majority owner differs from the operator (the commercial target can be the owner, not whoever operates).
- **54 units** are in plants with more than one owner.

## New fields in the enriched base

planned_retirement_year, majority_owner, owner_pct, n_owners, owner_basis, operator_is_majority_owner, capacity_factor_2024, cf_capped, est_hours_per_year, est_eoh, eoh_zone, peaker_flag (the two flagged fields were added in the correction of 14 Dec 2026; detail in the data dictionary).
