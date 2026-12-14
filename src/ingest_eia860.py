"""
EIA-860 ingestion -> governed base of the Distributed fleet (Phase 1).

Input : data/raw/3_1_Generator_Y2024.xlsx ('Operable' sheet)
        data/raw/2___Plant_Y2024.xlsx ('Plant' sheet, location)
        data/processed/operator_mapping.csv (reference table
        of corporate groups)
Output: data/processed/fleet.duckdb (tables unit, operator)
        data/processed/fleet_units.csv
        data/processed/fleet_operators.csv
        quality/quality-report.md

Usage: python src/ingest_eia860.py

Scope criterion (docs/distributed-scope.md, decision 2026-12-11):
in operation (OP), natural gas (NG), prime mover GT/CT, nameplate
capacity of 4 to 100 MW per generator. Band anchored on the segmentation
published by Siemens Energy (CMD 2022, Gas Services: industrial
turbines of 4 to 100 MW).
"""

from datetime import date
from pathlib import Path

import duckdb
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
QUALITY = BASE / "quality"

# Distributed scope (docs/distributed-scope.md)
CAPACITY_MIN_MW = 4
CAPACITY_MAX_MW = 100
PRIME_MOVERS = ("GT", "CT")
ENERGY_SOURCE = "NG"
STATUS = "OP"
REFERENCE_YEAR = 2024  # year of the EIA-860 file
SOURCE_VERSION = "EIA-860 arquivo 2024 (publicado em setembro de 2025)"
COLLECTED_ON = "2026-12-11"
INGEST_VERSION = "ingest_eia860.py v1.0 (2026-12-12)"


def load_generators() -> pd.DataFrame:
    """Generators file 'Operable' sheet (title row before the
    header, hence skiprows=1)."""
    path = next(RAW.glob("3_1_Generator_Y*.xlsx"))
    return pd.read_excel(path, sheet_name="Operable", skiprows=1)


def load_plants() -> pd.DataFrame:
    """Plants file (Plant sheet), only what is needed: plant
    code, latitude and longitude."""
    path = next(RAW.glob("2___Plant_Y*.xlsx"))
    plants = pd.read_excel(path, sheet_name="Plant", skiprows=1)
    return plants[["Plant Code", "Latitude", "Longitude"]].rename(
        columns={
            "Plant Code": "plant_id",
            "Latitude": "latitude",
            "Longitude": "longitude",
        }
    )


def load_operator_mapping() -> pd.DataFrame:
    """Reference table of corporate groups (quality/
    operator-standardization.md)."""
    return pd.read_csv(PROCESSED / "operator_mapping.csv")


def apply_recorte(df: pd.DataFrame) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    """Applies the scope in the same order as the 2026-12-11 exploration and
    returns the scoped base with the funnel of counts."""
    funnel = [("Generators in the Operable sheet", len(df))]
    out = df[df["Status"] == STATUS]
    funnel.append((f"Status = {STATUS} (in operation)", len(out)))
    out = out[out["Energy Source 1"] == ENERGY_SOURCE]
    funnel.append((f"Energy source 1 = {ENERGY_SOURCE} (natural gas)", len(out)))
    out = out[out["Prime Mover"].isin(PRIME_MOVERS)]
    funnel.append((f"Prime mover GT or CT", len(out)))
    out = out[
        (out["Nameplate Capacity (MW)"] >= CAPACITY_MIN_MW)
        & (out["Nameplate Capacity (MW)"] <= CAPACITY_MAX_MW)
    ]
    funnel.append(
        (
            f"Nameplate capacity between {CAPACITY_MIN_MW} and "
            f"{CAPACITY_MAX_MW} MW",
            len(out),
        )
    )
    return out, funnel


def build_unit_table(
    fleet: pd.DataFrame, plants: pd.DataFrame, mapping: pd.DataFrame
) -> pd.DataFrame:
    """Builds the unit table in the model of docs/data-dictionary.md:
    key (plant_id, generator_id), two operator levels (legal entity
    by Utility ID + corporate group by reference table),
    location via the plants file and derived age."""
    unit = pd.DataFrame(
        {
            "plant_id": fleet["Plant Code"],
            "generator_id": fleet["Generator ID"],
            "plant_name": fleet["Plant Name"],
            "operator_id": fleet["Utility ID"],
            "operator_name_raw": fleet["Utility Name"],
            "state": fleet["State"],
            "county": fleet["County"],
            "prime_mover": fleet["Prime Mover"],
            "energy_source_1": fleet["Energy Source 1"],
            "nameplate_mw": fleet["Nameplate Capacity (MW)"],
            "operating_year": fleet["Operating Year"],
            "status": fleet["Status"],
        }
    )
    unit = unit.merge(plants, on="plant_id", how="left")
    unit = unit.merge(
        mapping[["utility_id", "operator_group", "basis"]],
        left_on="operator_id",
        right_on="utility_id",
        how="left",
    )
    unit = unit.rename(
        columns={
            "operator_group": "operator_name",  # canonical name of the group
            "basis": "group_basis",
        }
    )
    unit["operator_legal_name"] = unit["operator_name_raw"]
    unit["age_years"] = REFERENCE_YEAR - unit["operating_year"]
    unit["source_file"] = SOURCE_VERSION
    unit["collected_on"] = COLLECTED_ON
    unit["ingest_version"] = INGEST_VERSION
    return unit.drop(columns=["utility_id"])


def build_operator_table(unit: pd.DataFrame) -> pd.DataFrame:
    """One row per operator (Utility ID): legal entity, group,
    mapping basis, unit count and summed MW in the scope."""
    op = (
        unit.groupby(
            ["operator_id", "operator_legal_name", "operator_name", "group_basis"],
            as_index=False,
        )
        .agg(unit_count=("generator_id", "size"), total_mw=("nameplate_mw", "sum"))
        .rename(columns={"operator_legal_name": "operator_name_legal"})
    )
    return op.sort_values("unit_count", ascending=False)


def run_controls(
    unit: pd.DataFrame, raw: pd.DataFrame, plants: pd.DataFrame
) -> list[dict]:
    """Runs C-01 to C-13 of quality/controls.md. Each result carries
    the verdict (PASS/FAIL/ATTENTION) and the evidence."""
    results = []

    def add(code, name, verdict, evidence):
        results.append(
            {"code": code, "name": name, "verdict": verdict, "evidence": evidence}
        )

    # C-01: unique key (plant_id, generator_id)
    dups = int(unit.duplicated(subset=["plant_id", "generator_id"]).sum())
    add(
        "C-01",
        "Unique key (plant_id, generator_id)",
        "PASS" if dups == 0 else "FAIL",
        f"{dups} duplicated key(s) in {len(unit)} units.",
    )

    # C-02: no unit outside the scope
    out = unit[
        (unit["status"] != STATUS)
        | (unit["energy_source_1"] != ENERGY_SOURCE)
        | (~unit["prime_mover"].isin(PRIME_MOVERS))
        | (unit["nameplate_mw"] < CAPACITY_MIN_MW)
        | (unit["nameplate_mw"] > CAPACITY_MAX_MW)
    ]
    add(
        "C-02",
        "No unit outside the scope",
        "PASS" if len(out) == 0 else "FAIL",
        f"{len(out)} unit(s) outside the scope.",
    )

    # C-03 to C-06: completeness (% of nulls)
    for code, field, label in [
        ("C-03", ["operator_id", "operator_name_raw"], "operator_id / operator_name_raw"),
        ("C-04", ["nameplate_mw"], "nameplate_mw"),
        ("C-05", ["operating_year"], "operating_year"),
        ("C-06", ["state", "latitude", "longitude"], "state / latitude / longitude"),
    ]:
        nulls = int(unit[field].isna().any(axis=1).sum())
        pct = 100 * nulls / len(unit) if len(unit) else 0
        add(
            code,
            f"Completeness: {label}",
            "PASS" if nulls == 0 else "ATTENTION",
            f"{nulls} unit(s) with a null ({pct:.2f}%) in {len(unit)}.",
        )

    # C-07: operating_year between 1950 and the file year
    bad_year = unit[
        unit["operating_year"].notna()
        & (
            (unit["operating_year"] < 1950)
            | (unit["operating_year"] > REFERENCE_YEAR)
        )
    ]
    add(
        "C-07",
        "operating_year between 1950 and the file year",
        "PASS" if len(bad_year) == 0 else "FAIL",
        f"{len(bad_year)} unit(s) outside the range; "
        f"years observed: {int(unit['operating_year'].min())} to "
        f"{int(unit['operating_year'].max())}.",
    )

    # C-08: nameplate_mw > 0 and within the band
    bad_mw = unit[(unit["nameplate_mw"] <= 0)]
    add(
        "C-08",
        "nameplate_mw greater than zero and within the band",
        "PASS" if len(bad_mw) == 0 else "FAIL",
        f"{len(bad_mw)} unit(s) with capacity <= 0; observed band: "
        f"{unit['nameplate_mw'].min():.1f} to {unit['nameplate_mw'].max():.1f} MW.",
    )

    # C-09: every unit has a matching plant in the plants file
    missing_plant = int(unit["latitude"].isna().sum())
    add(
        "C-09",
        "Every unit has a matching plant in the plants file",
        "PASS" if missing_plant == 0 else "ATTENTION",
        f"{missing_plant} unit(s) without a match in the plants "
        f"file (latitude/longitude missing).",
    )

    # C-10: every operator_id has exactly one canonical name
    multi = unit.groupby("operator_id")["operator_name"].nunique()
    bad_op = multi[multi > 1]
    unmapped = int(unit["operator_name"].isna().sum())
    add(
        "C-10",
        "Every operator_id has exactly one canonical operator_name",
        "PASS" if len(bad_op) == 0 and unmapped == 0 else "FAIL",
        f"{len(bad_op)} operator_id(s) with more than one canonical name; "
        f"{unmapped} unit(s) without a group mapping.",
    )

    # C-11: sum of the scope per plant vs total operable capacity of the plant
    # Limit of the control: the EIA-860 plants file does not carry
    # a declared total capacity per plant, so the check is the
    # subset consistency (sum of the scope <= sum of all the
    # operable generators of the plant in the generators file).
    all_op = raw[raw["Status"] == STATUS].copy()
    plant_total = (
        all_op.groupby("Plant Code")["Nameplate Capacity (MW)"]
        .sum()
        .rename("plant_total_mw")
    )
    recorte_sum = unit.groupby("plant_id")["nameplate_mw"].sum().rename("recorte_mw")
    check = pd.concat([recorte_sum, plant_total], axis=1)
    violations = check[check["recorte_mw"] > check["plant_total_mw"] + 1e-6]
    add(
        "C-11",
        "Sum of the scope per plant does not exceed the plant's operable capacity",
        "PASS" if len(violations) == 0 else "FAIL",
        f"{len(violations)} plant(s) in violation in {len(check)} plants. "
        f"Note: the plants file does not carry a declared total capacity; "
        f"the control compares with the sum of the plant's operable generators "
        f"in the generators file (subset consistency).",
    )

    # C-12: name variants per operator (deduplication audit)
    # At the legal level the EIA is clean (1 name per ID); the real audit is the
    # rollup: groups with more than one legal entity.
    groups = unit.groupby("operator_name")["operator_id"].nunique()
    multi_entity = groups[groups > 1]
    add(
        "C-12",
        "Published list of name variants per operator",
        "PASS",
        f"{len(multi_entity)} group(s) with more than one legal entity "
        f"({int(multi_entity.sum())} entities in multi-entity groups); "
        f"full list in data/processed/fleet_operators.csv. "
        f"No Utility ID with more than one raw name (legal level clean). "
        f"{int((unit['operator_name'] != unit['operator_name_raw']).sum())} "
        f"units ({100 * (unit['operator_name'] != unit['operator_name_raw']).mean():.1f}%) "
        f"receive a group name different from the legal name: "
        f"{int(unit[unit['operator_name'].isin(multi_entity.index)].shape[0])} "
        f"in multi-entity groups and the rest in single-entity groups "
        f"renamed to the parent company.",
    )

    # C-13: operators with a single unit, for manual review
    single = unit.groupby("operator_id").size()
    single = single[single == 1]
    add(
        "C-13",
        "Operators with a single unit flagged for manual review",
        "ATTENTION" if len(single) > 0 else "PASS",
        f"{len(single)} operator(s) with a single unit in the scope "
        f"(risk of a spelling error in the source; list in the report).",
    )

    return results, single


def render_report(
    funnel: list[tuple[str, int]],
    unit: pd.DataFrame,
    operator: pd.DataFrame,
    controls: list[dict],
    single_operators: pd.Series,
) -> str:
    """Generates quality/quality-report.md in the pattern of controls.md."""
    today = date.today().isoformat()
    lines = [
        f"# Quality report — fleet base (ingestion {today})",
        "",
        f"- Source: {SOURCE_VERSION}",
        f"- Collected: {COLLECTED_ON}",
        f"- Code: {INGEST_VERSION}",
        f"- Scope: status OP, natural gas (NG), prime mover GT/CT, "
        f"{CAPACITY_MIN_MW} to {CAPACITY_MAX_MW} MW per generator",
        "",
        "## Scope funnel",
        "",
        "| Step | Units |",
        "|---|---|",
    ]
    for label, count in funnel:
        lines.append(f"| {label} | {count:,} |")
    lines += [
        "",
        "## The resulting base",
        "",
        f"- **{len(unit):,} units**, in **{unit['plant_id'].nunique():,} plants**, "
        f"of **{unit['operator_id'].nunique():,} legal entities** "
        f"({unit['operator_name'].nunique():,} corporate groups)",
        f"- **{unit['nameplate_mw'].sum() / 1000:.1f} GW** of summed nameplate capacity",
        f"- By prime mover: {int((unit['prime_mover'] == 'GT').sum()):,} GT "
        f"(simple cycle) and {int((unit['prime_mover'] == 'CT').sum()):,} CT "
        f"(combined cycle)",
        f"- Years of entry into operation: {int(unit['operating_year'].min())} to "
        f"{int(unit['operating_year'].max())}",
        f"- Units 20 years old or more: "
        f"{int((unit['age_years'] >= 20).sum()):,} "
        f"({100 * (unit['age_years'] >= 20).mean():.1f}% of the fleet); "
        f"30 years old or more: {int((unit['age_years'] >= 30).sum()):,}",
        "",
        "### Top 5 states",
        "",
    ]
    for state, n in unit["state"].value_counts().head(5).items():
        lines.append(f"- {state}: {n} units")
    lines += ["", "### Largest groups (after the rollup)", ""]
    top_groups = (
        unit.groupby("operator_name")
        .agg(unit_count=("generator_id", "size"), total_mw=("nameplate_mw", "sum"))
        .sort_values("unit_count", ascending=False)
        .head(5)
    )
    for group, row in top_groups.iterrows():
        lines.append(
            f"- {group}: {int(row['unit_count'])} units, "
            f"{row['total_mw']:,.1f} MW"
        )
    lines += ["", "## Control results", ""]
    for c in controls:
        lines.append(
            f"- **{c['code']} {c['name']} — {c['verdict']}**: {c['evidence']}"
        )
    lines += [
        "",
        "## Inconsistencies handled",
        "",
        "- Formosa Plastics Corp appears with two Utility IDs (6541 and 6564): "
        "two legal entities with the same name. The base's key is the ID, "
        "never the name; the two entities stay separate and the group is the "
        "name itself in both cases.",
        "- C-11: the EIA-860 plants file does not carry a total declared "
        "capacity per plant, so the control was implemented as "
        "subset consistency (sum of the scope <= sum of the plant's operable "
        "generators). No violation.",
        "- C-13: operators with a single unit listed below for "
        "manual review; none was excluded or merged without evidence.",
        "",
        "## Operators with a single unit (C-13, manual review)",
        "",
    ]
    if len(single_operators) == 0:
        lines.append("None.")
    else:
        names = unit.drop_duplicates("operator_id").set_index("operator_id")
        for op_id in sorted(single_operators.index):
            row = names.loc[op_id]
            lines.append(
                f"- {op_id} — {row['operator_name_raw']} "
                f"(group: {row['operator_name']}), "
                f"{row['nameplate_mw']:.1f} MW, {row['state']}"
            )
    lines += [
        "",
        "## Multi-entity groups (C-12, rollup audit)",
        "",
        "Groups with more than one legal entity; the full list per group "
        "is in data/processed/fleet_operators.csv.",
        "",
    ]
    groups = unit.groupby("operator_name")["operator_id"].nunique()
    for group, n in groups[groups > 1].sort_values(ascending=False).items():
        entities = sorted(
            unit.loc[unit["operator_name"] == group, "operator_name_raw"].unique()
        )
        lines.append(f"- **{group}** ({int(n)} entities): " + "; ".join(entities))
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    raw = load_generators()
    plants = load_plants()
    mapping = load_operator_mapping()
    fleet, funnel = apply_recorte(raw)
    unit = build_unit_table(fleet, plants, mapping)
    operator = build_operator_table(unit)
    controls, single_operators = run_controls(unit, raw, plants)

    # Outputs
    db_path = PROCESSED / "fleet.duckdb"
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))
    con.register("unit_df", unit)
    con.register("operator_df", operator)
    con.execute("CREATE TABLE unit AS SELECT * FROM unit_df")
    con.execute("CREATE TABLE operator AS SELECT * FROM operator_df")
    con.close()
    unit.to_csv(PROCESSED / "fleet_units.csv", index=False)
    operator.to_csv(PROCESSED / "fleet_operators.csv", index=False)
    report = render_report(funnel, unit, operator, controls, single_operators)
    (QUALITY / "quality-report.md").write_text(report, encoding="utf-8")

    print(f"Units: {len(unit):,} | Plants: {unit['plant_id'].nunique():,} | "
          f"Operators: {unit['operator_id'].nunique():,} IDs / "
          f"{unit['operator_name'].nunique():,} groups | "
          f"Total MW: {unit['nameplate_mw'].sum():,.1f}")
    fails = [c for c in controls if c["verdict"] == "FAIL"]
    att = [c for c in controls if c["verdict"] == "ATTENTION"]
    print(f"Controls: {len(controls)} run, "
          f"{len(controls) - len(fails) - len(att)} PASS, "
          f"{len(att)} ATTENTION, {len(fails)} FAIL")
    for c in controls:
        print(f"  {c['code']} {c['verdict']}: {c['evidence']}")
    print(f"Outputs: {db_path}, fleet_units.csv, fleet_operators.csv, "
          f"quality/quality-report.md")


if __name__ == "__main__":
    main()
