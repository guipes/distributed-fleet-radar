"""
Enrichments 1 and 2 (phase 2).

1) EIA-923, Page 1: annual net generation by plant x prime mover (NG).
   -> capacity factor of the plant x prime mover (year 2024)
   -> equivalent hours per year = CF x 8760, attributed to the plant's units
   -> estimated accumulated EOH = hours/year x age  (ESTIMATE: assumes the
      2024 CF representative of the unit's life; see docs/service-window.md)
   -> zone by hours: H0 <16k | H1 16-32k | H2 32-48k | H3 >=48k
   -> cf_capped: True when the raw CF of the plant x prime mover exceeds
      1.0 (Page 1 generation greater than the GT/CT summer capacity
      base, typical of cogeneration); the published CF is capped at 1.0 and the
      EOH of these units is a CEILING (age x 8,760), not a point
      estimate. Method correction of 14 Dec 2026, see the project decision log.
   -> peaker_flag: True when the unit is in the decision zone by
      age (Z2/Z3) but below the 24,000 estimated EOH tier: old
      on paper, light in hours, peaker profile; the wear from starts
      is not captured (EIA does not publish starts).
   (Page 4, per generator, was discarded: it covers only the monthly sample and uses
   another ID scheme; it matched 15% of the units, all CT.)

2) EIA-860 (files already downloaded):
   -> Planned Retirement Year (announced retirement year)
   -> Owner file: majority owner per generator and % held.
      The file only lists generators with a distinct owner or co-ownership;
      with no record, owner = operator at 100%, with the basis recorded.

Output: output/fase2/unidades-enriquecidas.csv + summary in the terminal.
Usage: python src/enrich.py
"""

from pathlib import Path

import duckdb
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
OUT = BASE / "output" / "fase2"
OUT.mkdir(parents=True, exist_ok=True)

MONTHS = [f"Net Generation\n{m}" for m in
          ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"]]


def eoh_zone(eoh: float) -> str:
    if pd.isna(eoh):
        return "sem dado"
    if eoh < 16_000:
        return "H0"
    if eoh < 32_000:
        return "H1"
    if eoh < 48_000:
        return "H2"
    return "H3"


def main() -> None:
    con = duckdb.connect(str(BASE / "data" / "processed" / "fleet.duckdb"), read_only=True)
    units = con.execute(
        """SELECT plant_id, generator_id, plant_name, state, operator_legal_name,
                  operator_name AS operator_group, prime_mover, nameplate_mw,
                  operating_year, age_years FROM unit"""
    ).df()
    con.close()
    units["plant_id"] = units["plant_id"].astype(int)

    gen = pd.read_excel(RAW / "3_1_Generator_Y2024.xlsx", sheet_name="Operable", skiprows=1)

    # --- Enrichment 2a: planned retirement + summer capacity ---
    aux = gen[["Plant Code", "Generator ID", "Planned Retirement Year", "Summer Capacity (MW)"]].copy()
    aux["planned_retirement_year"] = pd.to_numeric(aux["Planned Retirement Year"], errors="coerce")
    units = units.merge(
        aux[["Plant Code", "Generator ID", "planned_retirement_year", "Summer Capacity (MW)"]],
        left_on=["plant_id", "generator_id"], right_on=["Plant Code", "Generator ID"],
        how="left",
    ).drop(columns=["Plant Code", "Generator ID"]).rename(
        columns={"Summer Capacity (MW)": "summer_mw"})

    # --- Enrichment 2b: majority owner ---
    own = pd.read_excel(RAW / "4___Owner_Y2024.xlsx", sheet_name=0, skiprows=1)
    own["Percent Owned"] = pd.to_numeric(own["Percent Owned"], errors="coerce")
    counts = own.groupby(["Plant Code", "Generator ID"]).size().rename("n_owners")
    own = own.sort_values("Percent Owned", ascending=False).drop_duplicates(
        ["Plant Code", "Generator ID"], keep="first")
    own = own.set_index(["Plant Code", "Generator ID"]).join(counts).reset_index()
    units = units.merge(
        own[["Plant Code", "Generator ID", "Owner Name", "Percent Owned", "n_owners"]],
        left_on=["plant_id", "generator_id"], right_on=["Plant Code", "Generator ID"],
        how="left",
    ).drop(columns=["Plant Code", "Generator ID"]).rename(
        columns={"Owner Name": "majority_owner", "Percent Owned": "owner_pct"})
    # The Owner file only lists generators with a distinct owner or co-ownership.
    # With no record, the governed reading is: owner = operator, 100%.
    sem_registro = units["majority_owner"].isna()
    units.loc[sem_registro, "majority_owner"] = units.loc[sem_registro, "operator_legal_name"]
    units.loc[sem_registro, "owner_pct"] = 1.0
    units.loc[sem_registro, "n_owners"] = 1
    units["owner_basis"] = sem_registro.map(
        {True: "operador (sem registro no arquivo Owner)",
         False: "arquivo Owner (EIA-860)"})
    units["operator_is_majority_owner"] = (
        units["majority_owner"].fillna("") == units["operator_legal_name"].fillna(""))

    # --- Enrichment 1: generation by plant x prime mover (EIA-923 Page 1) ---
    # Page 4 (per generator) covers only the monthly sample and uses another
    # ID scheme (it matched 15% of the units, only CT). Page 1 is plant x prime
    # mover x fuel: a single consistent method for the whole fleet.
    p1 = pd.read_excel(
        RAW / "eia923_2024" / "EIA923_Schedules_2_3_4_5_M_12_2024_Final.xlsx",
        sheet_name="Page 1 Generation and Fuel Data", skiprows=5,
        usecols=["Plant Id", "Reported\nPrime Mover", "Reported\nFuel Type Code",
                 "Net Generation\n(Megawatthours)", "YEAR"])
    p1 = p1[(p1["YEAR"] == 2024) & (p1["Reported\nFuel Type Code"] == "NG")
            & (p1["Reported\nPrime Mover"].isin(["GT", "CT"]))]
    p1["Net Generation\n(Megawatthours)"] = pd.to_numeric(
        p1["Net Generation\n(Megawatthours)"], errors="coerce")
    plant_pm_gen = p1.groupby(["Plant Id", "Reported\nPrime Mover"], as_index=False)[
        "Net Generation\n(Megawatthours)"].sum().rename(
        columns={"Net Generation\n(Megawatthours)": "plant_pm_mwh"})

    # Denominator: summer capacity of ALL the plant's NG GT/CT generators
    # (not only those in the scope), which is the universe the Page 1 generation covers.
    gen_all = gen[(gen["Status"] == "OP") & (gen["Energy Source 1"] == "NG")
                  & (gen["Prime Mover"].isin(["GT", "CT"]))].copy()
    gen_all["Summer Capacity (MW)"] = pd.to_numeric(
        gen_all["Summer Capacity (MW)"], errors="coerce")
    plant_pm_cap = gen_all.groupby(["Plant Code", "Prime Mover"], as_index=False)[
        "Summer Capacity (MW)"].sum().rename(
        columns={"Summer Capacity (MW)": "plant_pm_mw"})

    cf = plant_pm_gen.merge(plant_pm_cap, left_on=["Plant Id", "Reported\nPrime Mover"],
                            right_on=["Plant Code", "Prime Mover"], how="inner")
    cf["cf_raw"] = cf["plant_pm_mwh"] / (cf["plant_pm_mw"] * 8760)
    # Declared ceiling (14 Dec 2026): raw CF above 1.0 is physically
    # impossible; it occurs in cogeneration, where the plant x prime mover
    # generation exceeds the GT/CT summer capacity base. The published CF is
    # capped at 1.0 and the unit is flagged in cf_capped; for it, the
    # estimated EOH is a ceiling (age x 8,760), not a point estimate.
    cf["cf_capped"] = cf["cf_raw"] > 1.0
    cf["capacity_factor_2024"] = cf["cf_raw"].clip(0, 1).round(3)
    units = units.merge(
        cf[["Plant Id", "Reported\nPrime Mover", "capacity_factor_2024", "plant_pm_mwh", "cf_capped"]],
        left_on=["plant_id", "prime_mover"], right_on=["Plant Id", "Reported\nPrime Mover"],
        how="left").drop(columns=["Plant Id", "Reported\nPrime Mover"]).rename(
        columns={"plant_pm_mwh": "annual_mwh"})
    units["cf_capped"] = units["cf_capped"].fillna(False)

    units["est_hours_per_year"] = (units["capacity_factor_2024"] * 8760).round(0)
    units["est_eoh"] = (units["est_hours_per_year"] * units["age_years"]).round(0)
    units["eoh_zone"] = units["est_eoh"].map(eoh_zone)
    units["age_zone"] = pd.cut(units["age_years"], [-1, 11, 20, 30, 500],
                               labels=["Z0", "Z1", "Z2", "Z3"])
    # Peaker (14 Dec 2026): old on paper (Z2/Z3) and light in hours (below
    # the 24,000 EOH tier). The hours-only criterion understates the wear
    # of this group, because equivalent hours count starts and the EIA does not
    # publish starts; the flag marks the understatement instead of hiding it.
    units["peaker_flag"] = (units["age_zone"].isin(["Z2", "Z3"])
                            & (units["est_eoh"] < 24_000))

    units.to_csv(OUT / "unidades-enriquecidas.csv", index=False)

    matched = units["capacity_factor_2024"].notna().mean()
    print(f"EIA-923 coverage (plant x prime mover): {matched:.0%} of the units with CF")
    print("\nZones by hours (estimated EOH):")
    print(units["eoh_zone"].value_counts().reindex(["H0", "H1", "H2", "H3", "sem dado"]).to_string())
    hot_age = units["age_zone"].isin(["Z2", "Z3"])
    hot_eoh = units["eoh_zone"].isin(["H2", "H3"])
    both = units[hot_age | hot_eoh]
    print(f"\nIn the decision zone by AGE (Z2/Z3): {hot_age.sum()}")
    print(f"In the decision zone by HOURS (H2/H3): {hot_eoh.sum()}")
    print(f"By age only (old on paper, light in hours): {(hot_age & ~hot_eoh & units['eoh_zone'].ne('sem dado')).sum()}")
    print(f"By hours only (young on paper, heavy in hours): {(hot_eoh & ~hot_age).sum()}")
    tier1 = units["est_eoh"] >= 24_000
    tier2 = units["est_eoh"] >= 48_000
    print(f"\nMilestone tiers (published reading since 14 Dec 2026):")
    print(f"  >=24,000 EOH (hot gas path inspection tier): {tier1.sum()} units, "
          f"{units.loc[tier1, 'nameplate_mw'].sum():,.0f} MW")
    print(f"  >=48,000 EOH (major overhaul tier): {tier2.sum()} units, "
          f"{units.loc[tier2, 'nameplate_mw'].sum():,.0f} MW")
    capped = units["cf_capped"]
    print(f"  CF capped at the 1.0 ceiling (cf_capped): {capped.sum()} units in the fleet, "
          f"{units.loc[capped & hot_eoh, 'nameplate_mw'].sum():,.0f} MW in H2/H3 "
          f"({(capped & hot_eoh).sum()} units)")
    pk = units["peaker_flag"]
    print(f"  Flagged peakers (Z2/Z3 and <24,000 EOH): {pk.sum()} units, "
          f"median of {units.loc[pk, 'est_hours_per_year'].median():,.0f} h/year")
    pr = units["planned_retirement_year"].notna()
    print(f"\nWith announced retirement: {pr.sum()} units, "
          f"{units.loc[pr, 'nameplate_mw'].sum():,.0f} MW")
    print(f"Majority owner differs from the operator: {(~units['operator_is_majority_owner']).sum()} units")
    print(f"Plants with more than one owner (per unit): {(units['n_owners'] > 1).sum()} units")
    print(f"\nFile: {OUT / 'unidades-enriquecidas.csv'}")


if __name__ == "__main__":
    main()
