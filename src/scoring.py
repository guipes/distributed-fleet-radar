"""
Phase 2 — service-window scoring and analytical products.

Reads the governed base (data/processed/fleet.duckdb), classifies each unit
in the service zone of docs/service-window.md (ESTIMATE by age) and
generates the phase 2 products in output/fase2/:
  - unidades-com-janela.csv     (unit by unit, with zone and score)
  - frota-por-janela.csv        (units and MW by zone)
  - frota-por-estado.csv        (units and MW by state and zone)
  - operadores-prioridade.csv   (groups ranked by fleet in Z2+Z3)

Usage: python src/scoring.py
"""

from pathlib import Path

import duckdb
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "output" / "fase2"
OUT.mkdir(parents=True, exist_ok=True)

ZONE_SQL = """
CASE
  WHEN age_years <= 11 THEN 'Z0'
  WHEN age_years <= 20 THEN 'Z1'
  WHEN age_years <= 30 THEN 'Z2'
  ELSE 'Z3'
END
"""
ZONE_WEIGHT = {"Z0": 0, "Z1": 1, "Z2": 2, "Z3": 3}


def main() -> None:
    con = duckdb.connect(str(BASE / "data" / "processed" / "fleet.duckdb"), read_only=True)
    units = con.execute(
        f"""SELECT plant_id, generator_id, plant_name, state, county,
                   operator_legal_name, operator_name AS operator_group,
                   prime_mover, nameplate_mw, operating_year, age_years,
                   latitude, longitude, {ZONE_SQL} AS service_zone
            FROM unit"""
    ).df()
    con.close()

    # Priority score: zone (0-3) weighted by the unit's capacity.
    units["priority_score"] = units.apply(
        lambda r: round(ZONE_WEIGHT[r["service_zone"]] * r["nameplate_mw"], 1), axis=1
    )
    units = units.sort_values("priority_score", ascending=False)
    units.to_csv(OUT / "unidades-com-janela.csv", index=False)

    by_zone = (
        units.groupby("service_zone")
        .agg(units=("generator_id", "count"), mw=("nameplate_mw", "sum"),
             avg_age=("age_years", "mean"))
        .reindex(["Z0", "Z1", "Z2", "Z3"])
        .round(1)
    )
    by_zone.to_csv(OUT / "frota-por-janela.csv")

    by_state = (
        units.pivot_table(index="state", columns="service_zone", values="generator_id",
                          aggfunc="count", fill_value=0)
        .reindex(columns=["Z0", "Z1", "Z2", "Z3"], fill_value=0)
    )
    by_state["total_units"] = by_state.sum(axis=1)
    by_state["total_mw"] = units.groupby("state")["nameplate_mw"].sum().round(0)
    by_state = by_state.sort_values("total_units", ascending=False)
    by_state.to_csv(OUT / "frota-por-estado.csv")

    hot = units[units["service_zone"].isin(["Z2", "Z3"])]
    ranking = (
        hot.groupby("operator_group")
        .agg(entities=("operator_legal_name", "nunique"),
             units_z2_z3=("generator_id", "count"), mw_z2_z3=("nameplate_mw", "sum"),
             avg_age_z2_z3=("age_years", "mean"), score=("priority_score", "sum"))
        .sort_values("score", ascending=False)
        .round(1)
    )
    ranking.to_csv(OUT / "operadores-prioridade.csv")

    print(by_zone.to_string())
    print("\nTop 10 grupos por score (Z2+Z3):")
    print(ranking.head(10).to_string())
    print(f"\nArquivos em {OUT}")


if __name__ == "__main__":
    main()
