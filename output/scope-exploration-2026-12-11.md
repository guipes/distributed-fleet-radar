# Scope exploration — EIA-860 2024 (11 December 2026)

First empirical pass over the generator file (Operable sheet), to validate the scope before the full ingestion. Numbers read from the real file, not estimated.

## The scope funnel

| Step | Units |
|---|---|
| Generators on the Operable sheet | 26,856 |
| Status = OP (in operation) | 24,662 |
| Energy source 1 = NG (natural gas) | 6,339 |
| Prime mover GT or CT | 3,310 |
| Nameplate capacity between 4 and 100 MW | **1,912** |

## The resulting base

- **1,912 units**, in **775 plants**, from **546 operators** (raw names, before standardization)
- **97.0 GW** of summed nameplate capacity
- By prime mover: 1,549 GT (simple cycle) and 363 CT (combined cycle)
- Years of entry into operation: 1957 to 2024

## Fleet age (reference 2024)

| Band | Units |
|---|---|
| 0 to 10 years | 212 |
| 11 to 20 years | 347 |
| 21 to 30 years | 738 |
| 31 to 40 years | 267 |
| More than 40 years | 348 |

**1,394 units (73%) are 20 years or older; 662 are 30 years or older.** This is the aged fleet that sustains the project's thesis: major inspection windows, modernization and service capture concentrate in it.

## Geography (top 5 states)

California 265, Texas 249, New York 117, Illinois 95, Michigan 79.

## Largest operators (raw names, top 5)

Tennessee Valley Authority 55, ProEnergy Services 50, U S Power Generating Company LLC 33, MidAmerican Energy 25, Salt River Project 24.

## Notes for ingestion

- The real EIA-860 column names were mapped (Utility ID/Name, Plant Code, Generator ID, Prime Mover, Energy Source 1, Nameplate Capacity (MW), Operating Year, Status) and the data dictionary was corrected with them.
- County comes in the generator file itself; latitude/longitude come from the plant file.
- Operator standardization (546 raw names) is real phase 1 work: groups with several legal names appear as distinct operators.
