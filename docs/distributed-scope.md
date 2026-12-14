# Distributed scope criterion (draft for validation)

The scope defines which EIA-860 units enter the base. Documented and revisable criterion; any change here requires regenerating the base and the quality report.

## Inclusion (all conditions)

1. `status = OP` (in operation). Planned and retired units stay out of the main base.
2. `energy_source_1 = NG` (natural gas).
3. `prime_mover` in (GT, CT): gas turbine or combined cycle. The steam part of the combined cycle (ST on the same plant) stays out; the gas unit is the GT/CT.
4. Generator capacity (`nameplate_mw`) between **4 MW and 100 MW**. The band is not a guess: it is the segmentation published by Siemens Energy itself. In the Gas Services presentation at Capital Market Day 2022, the company divides the business into large turbines (100 to 600 MW) and industrial turbines (**4 to 100 MW**), the distributed segment. Checking against the portfolio: the smallest current machine is the SGT-A05 (4 to 6 MW) and the largest of the industrial and aeroderivative line is the SGT-A65 (58 to 71 MW), with the SGT-800 at 45 to 62 MW; the smallest heavy-duty, the SGT6-2000E, is 117 MW, already above the ceiling. The 4 to 100 MW band covers the whole real Distributed fleet, with margin, and excludes the large fleet.

## Decision

- 2026-12-11: band defined at 4 to 100 MW, anchored on the segmentation published by Siemens Energy (Gas Services CMD 2022) and checked against the gas turbine portfolio brochure. It replaces the provisional 3 to 150 MW band of the initial skeleton, which was too wide at the ceiling (it would include a 117 MW heavy-duty) and unanchored at the floor.

## Points to watch in phase 1

- CT units record the capacity of the set; check at ingestion whether there is double counting with GTs of the same plant.
- Aeroderivative vs industrial is not an EIA-860 field; the distinction, when needed, enters in the enrichment (phase 2), with declared confidence.
- The band also captures the equivalent machines of competitors (GE Vernova, Mitsubishi Power, Solar Turbines), which is intended: the base is of the addressable fleet, not only of the Siemens fleet.

## Out of scope in this version

- Canada and Mexico (EIA-860 covers the US; the extension is left for a future version, with the equivalent sources).
- Operating hours and maintenance history (not public; the service window is inference by age).
