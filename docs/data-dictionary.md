# Data dictionary — fleet master data model (draft)

Primary source: EIA-860 (generator file, Operable sheet; plant file for location).
Each field has a declared source and rule. Fields marked ESTIMATE are inference, never source fact.

## Entity: Unit (one row per generator)

| Field | Source | Rule / note |
|---|---|---|
| plant_id | EIA-860 Generator: Plant Code | Plant code (key together with generator_id) |
| generator_id | EIA-860 Generator: Generator ID | Generator identifier within the plant |
| plant_name | EIA-860 Generator: Plant Name | Plant name |
| operator_id | EIA-860 Generator: Utility ID | Operator code |
| operator_name_raw | EIA-860 Generator: Utility Name | Name as it comes from the source |
| operator_name | standardization (phase 1) | Canonical name of the operator group, after deduplication |
| state | EIA-860 Generator: State | Plant state |
| county | EIA-860 Generator: County | County |
| latitude / longitude | EIA-860 Plant | Plant coordinates |
| prime_mover | EIA-860 Generator: Prime Mover | GT = gas turbine; CT = combined cycle (see scope) |
| energy_source_1 | EIA-860 Generator: Energy Source 1 | NG = natural gas |
| nameplate_mw | EIA-860 Generator: Nameplate Capacity (MW) | Generator nameplate capacity, in MW |
| operating_year | EIA-860 Generator: Operating Year | Year of entry into operation |
| status | EIA-860 Generator: Status | OP = in operation (the scope uses only OP) |
| age_years | derived | reference year − operating_year |
| manufacturer | enrichment | Does NOT come consistently from EIA-860; fill only with a cited source |
| manufacturer_confidence | enrichment | alta / média / baixa (high / medium / low, the values stored in the base), according to the source of the attribution |
| tranche (plant_attribution) | enrichment 3 | Round of the attribution: 1 = plants 1 to 15 of the ranking, 2 = 16 to 30 (plus Tait, pending from tranche 1) |
| service_holder (service_holders) | data pass | Who holds the plant's service/O&M today, when a public source supports it; status localizado / evidencia parcial / nao localizado (located / partial evidence / not located, the values stored in the base), with type (OEM LTSA, independent O&M, operator, partial scope) and research date |
| service_zone (age_zone) | derived (phase 2) | Zone by age: Z0 0-11, Z1 12-20, Z2 21-30, Z3 31+ years |
| planned_retirement_year | EIA-860 Generator: Planned Retirement Year | Announced retirement year; empty when there is no announcement |
| majority_owner | EIA-860 Owner + rule | Owner with the largest % of the generator; with no record in the Owner file, owner = operator (see owner_basis) |
| owner_pct | EIA-860 Owner | Fraction held by the majority owner (0 to 1); 1.0 when owner = operator by rule |
| n_owners | EIA-860 Owner | Number of owners of the generator; 1 when there is no record |
| owner_basis | enrichment | "arquivo Owner (EIA-860)" or "operador (sem registro no arquivo Owner)" (the values stored in the base: Owner file (EIA-860) / operator (no record in the Owner file)) |
| operator_is_majority_owner | derived | True when the majority owner is the operator itself |
| capacity_factor_2024 | ESTIMATE (EIA-923 Page 1) | 2024 capacity factor of the plant × prime mover (NG generation ÷ NG GT/CT summer capacity × 8,760), capped at the 1.0 ceiling (see cf_capped) |
| cf_capped | ESTIMATE (derived, 14 Dec 2026) | True when the raw CF of the plant × prime mover exceeded 1.0 (or the ratio was undefined due to zero summer capacity) and the published CF was capped at 1.0; in these units est_eoh is a ceiling (age × 8,760), not a point estimate |
| est_hours_per_year | ESTIMATE | Equivalent hours per year = capacity_factor_2024 × 8,760 |
| est_eoh | ESTIMATE | Estimated accumulated EOH = est_hours_per_year × age_years (assumption: 2024 CF representative of life) |
| eoh_zone | ESTIMATE | Zone by hours: H0 <16k, H1 16-32k, H2 32-48k, H3 ≥48k EOH. Published reading since 14 Dec 2026 in two milestone tiers: ≥24k EOH (hot gas path) and ≥48k EOH (major overhaul); the single 32k cut was retired |
| peaker_flag | ESTIMATE (derived, 14 Dec 2026) | True when the unit is in Z2/Z3 by age and below 24,000 estimated EOH: peaker profile, wear from starts unmeasured (EIA does not publish starts) |

## Entity: Operator

| Field | Source | Rule / note |
|---|---|---|
| operator_id | EIA-860: Utility ID | Key (the ID, never the name: Formosa Plastics Corp has two IDs) |
| operator_name | EIA-860: Utility Name | Name of the legal entity |
| operator_group | reference table (data/processed/operator_mapping.csv) | Corporate group (parent); when no parent is identified, it is the legal entity itself |
| group_basis | reference table | "grupo corporativo (controladora)" or "grupo = entidade legal" (the values stored in the base: corporate group (parent) / group = legal entity), per record |
| unit_count | derived | Units in the scope |
| total_mw | derived | Sum of nameplate_mw in the scope |

## Lineage

The whole base carries: source (EIA-860, file year), collection date and version of the ingestion code that generated it.
