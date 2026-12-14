# Quality controls — fleet base (phase 1)

Standard: each control has a name, what it checks and the result in the report generated at each ingestion. No control is removed without a record in the project's decision log.

## Identity and uniqueness
- C-01: key (plant_id, generator_id) unique in the base.
- C-02: no unit outside the scope (status, energy source, prime_mover, capacity band) present in the base.

## Completeness (per field, % of nulls)
- C-03: operator_id and operator_name_raw.
- C-04: nameplate_mw.
- C-05: operating_year.
- C-06: state; latitude/longitude via the plant file.

## Consistency
- C-07: operating_year between 1950 and the file year, inclusive.
- C-08: nameplate_mw greater than zero and within the scope band.
- C-09: every unit has a corresponding plant in the plant file.
- C-10: every operator_id has exactly one canonical operator_name after standardization.
- C-11: sum of nameplate_mw per plant does not exceed the plant's declared capacity beyond a recorded tolerance.

## Operator standardization
- C-12: list of name variants per operator published in the report (deduplication audit).
- C-13: operators with a single unit flagged for manual review (risk of spelling error in the source).

## Report

At each ingestion, `quality/quality-report.md` is regenerated with: date, EIA-860 version, unit count before and after the scope, the result of each control and the list of treated inconsistencies.
