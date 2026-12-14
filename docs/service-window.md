# Service-window heuristic (ESTIMATE — phase 2)

The service window is an **estimate** built on the unit's age and, since the refinement of 12 December 2026, on the estimated equivalent hours derived from actual generation. It is not a fact from the source and is never presented as one: real operating hours are not public, and maintenance intervals depend on hours (and on starts).

## The logic

The public intervals for this class of machine are counted in equivalent operating hours (EOH): hot gas path inspections in the 12,000 to 24,000 EOH range and major overhauls in the 32,000 to 48,000 EOH range (public industry references: SGT-A35 with major overhaul between 32,000 and 40,000 hours; SGT-500 with first major overhaul at 40,000 hours; SGT-800 with intervals up to 60,000 EOH).

Because the duty regime varies (a peaking unit runs a few hundred hours a year; cogeneration runs 6,000+), age alone does not set the maintenance date. What it does mark, with good margin, is the **decision zone** the unit is in:

| Zone | Age | Reading |
|---|---|---|
| Z0 — new | 0 to 11 years | Outside the first major window in most regimes; service is routine and minor inspections |
| Z1 — first major window | 12 to 20 years | Territory of the first major overhaul in intermediate and heavy regimes |
| Z2 — second window | 21 to 30 years | Second major cycle; the decision to keep, repower or modernize begins |
| Z3 — modernization and life | 31 years or more | Decision zone for modernization, upgrade or retirement; highest strategic value per unit |

## The hours reading: two tiers tied to the real milestones (correction of 14 Dec 2026)

The published hours reading **no longer uses a single cut at 32,000 EOH**. That cut was the lower edge of the major overhaul range, not a maintenance milestone: no inspection event happens at 32,000 hours. Since 14 December 2026, the reading is in two tiers, each tied to a real manufacturer milestone:

| Tier | Criterion (estimated EOH) | Milestone | Units | MW (nameplate) |
|---|---|---|---|---|
| Hot gas path | 24,000 EOH or more | Hot gas path inspection (upper edge of the public 12-24k range) | 790 | 38,143 |
| Major overhaul | 48,000 EOH or more | Major overhaul (upper edge of the public 32-48k range; industry references go to 48-50k) | 533 | 23,594 |

The old count of 695 units (32,000 EOH or more, 32,198 MW) is retired as a simplification; it survives only as the sum of bands H2+H3 in the data (see below), never as the published zone.

The H0 to H3 bands still exist in the base, because code and products depend on them: H0 <16k, H1 16-32k, H2 32-48k, H3 48k or more. The major overhaul tier coincides with H3; the hot gas path tier is the set EOH ≥ 24k, which cuts H1 and H2 in the middle. Whoever reads the base uses the milestone tiers; whoever reads the raw data uses the bands.

## Capacity factor cap (declared on 14 Dec 2026)

The capacity factor is computed at plant × prime mover level: 2024 NG generation (EIA-923 Page 1) divided by the summer capacity of all the plant's NG GT/CT generators (EIA-860) × 8,760. At cogeneration plants, that raw ratio exceeds 100%, which is physically impossible: the generation attributed to the prime mover exceeds the GT/CT capacity base (steam and out-of-scope generators enter the generation, not the denominator).

Rule: **the published CF is capped at 1.0, and the unit is flagged in the `cf_capped` column**. In the current base, 43 units of the fleet have `cf_capped = True`; 42 of them are in the two milestone tiers (1,509 MW of nameplate). Of those 42, 39 have a finite raw CF above 1.0 (1,224 MW) and 3 are plants with zero summer capacity recorded in the source (Frontier GT01 and Brandywine 1 and 2; 285 MW), where the ratio is undefined and the cap was also applied. For all of them, the estimated EOH is a **ceiling, not a point estimate**: with CF locked at 1.0, EOH becomes age × 8,760, the physical maximum possible. The visible case is the ExxonMobil Baytown Refinery: the 6 flagged GT turbines display EOH from 306,600 to 411,720, which is exactly age × 8,760. They remain in the tiers under any reading (they run in a heavy regime), but the displayed number is the upper bound.

## Starts: the caveat and the peaker flag (14 Dec 2026)

Manufacturers measure wear in **equivalent** hours, which count starts on top of fired hours: each start weighs as additional operating hours. EIA-860 and EIA-923 **do not publish starts**, and no public data substitutes for them. Declared consequence: the hours-only criterion **understates the wear of peaking units**, which start many times and run few hours per year.

The base flags this group instead of hiding it: the `peaker_flag` column is true for a unit that is in the decision zone by age (Z2/Z3) but below the hot gas path tier (less than 24,000 estimated EOH). There are **781 units**, with a median of **175 hours per year** (mean 261): old on paper, light in hours, the typical peaker profile. The correct reading of these units is "outside the tier by hours, with wear from starts unmeasured", never "no service need".

Reconciliation note: measured against the retired 32,000 EOH cut, the same group would have 857 units with hours data (median 219 h/year), plus 3 without an hours estimate, 860 in total. The two numbers describe the same phenomenon against different rulers; the flag uses the current ruler, the 24,000 one.

## Priority score (bands published on 14 Dec 2026)

The phase 2 score is in `src/scoring.py` and is auditable here, without opening the code:

- Each unit receives the weight of its **age zone**: Z0 (0 to 11 years) = **0**; Z1 (12 to 20) = **1**; Z2 (21 to 30) = **2**; Z3 (31 or more) = **3**.
- **Unit score = zone weight × nameplate capacity (MW)**, rounded to 1 decimal place. A unit in Z0 has score 0 by construction.
- The **operator ranking** (`output/fase2/operadores-prioridade.csv`) sums the score of the group's units **only in Z2/Z3**, and publishes alongside: legal entities, units in Z2/Z3, MW in Z2/Z3 and mean age in Z2/Z3.
- The group briefs (`src/briefs.py`) use the same form over the **hours bands** of the hot set: H2 = 2, H3 = 3, score = weight × nameplate MW, summed by group.
- The panel (`src/panel.py`) uses the form over the four hours bands: H0 = 0, H1 = 1, H2 = 2, H3 = 3, `priority_h` = weight × nameplate MW, and ranks groups by summing `priority_h` of the hot units (H2/H3).

These are three applications of the same design (band weight × MW), each over its own ruler: age in phase 2, bands H2/H3 in the briefs, bands H0-H3 in the panel. The rankings must not be mixed, and any score number that does not come out of one of these three formulas is not from this project.

## Declared assumptions

1. Age computed against the year of the EIA-860 file (2024).
2. The zone is a proxy by age, not a per-unit forecast; peaking units can be "young in hours" even at 25 years, and cogeneration units can be "old in hours" at 12.
3. Refinement applied on 12 December 2026: EIA-923 (Page 1, generation by plant × prime mover) provided each plant's 2024 capacity factor, and the zone by hours (H0 to H3, over estimated accumulated EOH) came to coexist with the zone by age. The two readings are published together, because they diverge informatively. Against the hot gas path tier (24k EOH), the unit-by-unit crossing is: 569 units are in both zones; 781 old on paper sit below the tier by hours (plus 3 without an hours estimate); 221 young on paper enter by hours; 790 units in total reach 24,000 estimated EOH. Detail in output/fase2/enrichment-1-2.md. Both zones remain an ESTIMATE.
4. The 2024 CF is treated as representative of the unit's whole life. Units usually run more when young, so the estimated EOH tends to be conservative for the older ones, except in units with `cf_capped`, where it is a ceiling (see the cap section).
5. Starts do not enter the estimated EOH, because there is no public starts data; the effect is declared and the exposed group is flagged (see the starts section).
6. Commercial priority combines zone and size: a large unit in Z2/Z3 is worth more attention than a small unit in the same zone (exact formula in the score section).

## Use

The tiers feed the operator ranking and the executive reading. In material outside the project, the correct formulation is "units in the hot gas path tier" or "in the major overhaul tier", never "units with maintenance coming due".
