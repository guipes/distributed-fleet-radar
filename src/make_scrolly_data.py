"""
Generates the scrollytelling CSVs (scrolly/data/) from the governed base.

No number is invented: each file is a projection of the files
published by phases 1 to 3, in the schema the page consumes.
Usage: python src/make_scrolly_data.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import connect  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "scrolly" / "data"
OUT.mkdir(parents=True, exist_ok=True)


def oem_code(manufacturer, siemens) -> str:
    if manufacturer is None or manufacturer != manufacturer:
        return "not attributed"
    if siemens is not None and pd.notna(siemens) and bool(siemens):
        return "Siemens"
    m = str(manufacturer)
    if m.startswith("GE"):
        return "GE Vernova"
    if m.startswith("ABB"):
        return "ABB/Alstom"
    if m.startswith("Siemens"):
        return "Siemens"
    return "not attributed"


def main() -> None:
    con = connect()
    units = con.execute("SELECT * FROM units").df()
    hot = con.execute("SELECT plant_id, generator_id, manufacturer, siemens_fleet, status "
                      "FROM hot_units").df()
    oem = {(r.plant_id, r.generator_id): oem_code(r.manufacturer, r.siemens_fleet)
           for r in hot.itertuples() if r.status == "atribuida"}

    u = pd.DataFrame({
        "unit_id": units["plant_id"].astype(str) + "-" + units["generator_id"],
        "plant_id": units["plant_id"],
        "plant_name": units["plant_name"],
        "state": units["state"],
        "group_owner": units["operator_group"],
        "operator": units["operator_legal_name"],
        "majority_owner": units["majority_owner"],
        "owner_differs_from_operator": ~units["operator_is_majority_owner"].astype(bool),
        "capacity_mw": units["nameplate_mw"].round(1),
        "age_years": units["age_years"],
        "capacity_factor_2024": units["capacity_factor_2024"].round(3),
        "eq_hours_estimated": units["est_eoh"].round(0),
        "zone_by_age": units["age_zone"].isin(["Z2", "Z3"]),
        # Published reading since 14 Dec 2026 (docs/service-window.md):
        # zone_by_hours = hot gas path tier (>=24k estimated EOH);
        # zone_major_overhaul = major overhaul tier (>=48k). The single
        # 32k cut (H2/H3) was retired as the published zone.
        "zone_by_hours": units["est_eoh"] >= 24_000,
        "zone_major_overhaul": units["est_eoh"] >= 48_000,
        "cf_capped": units["cf_capped"].astype(bool),
        "peaker_flag": units["peaker_flag"].astype(bool),
        "oem": [oem.get((p, g), "not attributed")
                for p, g in zip(units["plant_id"], units["generator_id"])],
        "retirement_year_declared": units["planned_retirement_year"],
    })
    u.to_csv(OUT / "units.csv", index=False)

    top = pd.read_csv(BASE / "output" / "fase2" / "top-plantas-atribuicao.csv")
    att = con.execute("SELECT * FROM attribution").df().set_index("plant_id")
    svc = con.execute("SELECT * FROM service_holders").df().set_index("plant_id")
    state_by_plant = units.groupby("plant_id")["state"].first()
    ev_map = {"localizado": "public", "evidencia parcial": "partial",
              "nao localizado": "not public"}
    rows = []
    for r in top.itertuples():
        pid = r.plant_id
        a = att.loc[pid] if pid in att.index else None
        s = svc.loc[pid] if pid in svc.index else None
        rows.append({
            "plant_id": pid, "plant_name": r.plant_name,
            "state": state_by_plant.get(pid, ""),
            "mw_in_zone": round(float(r.mw), 1),
            "oem": (oem_code(a["manufacturer"], a["siemens_fleet"])
                    if a is not None and a["status"] == "atribuida" else "not attributed"),
            "service_holder": (s["service_holder"] if s is not None
                               and s["status"] in ("localizado", "evidencia parcial") else ""),
            "service_evidence": (ev_map.get(s["status"], "not public")
                                 if s is not None else "not public"),
            "source_url": (s["source_url"] if s is not None and s["source_url"] == s["source_url"]
                           else (a["source_url"] if a is not None else "")),
        })
    pd.DataFrame(rows).to_csv(OUT / "plants_top30.csv", index=False)

    sig = con.execute("SELECT * FROM signals").df()
    plant_id_by_name = units.groupby("plant_name")["plant_id"].first().to_dict()
    hot_by_plant = u[u["zone_by_hours"]].groupby("plant_id").agg(
        n=("unit_id", "count"), mw=("capacity_mw", "sum"))
    hot_by_group = u[u["zone_by_hours"]].groupby("group_owner").agg(
        n=("unit_id", "count"), mw=("capacity_mw", "sum"))
    meta = {  # (type in the page schema, year, short English horizon) per plant or group
        "Johnsonville": ("life extension", 2025, "10 of 16 units kept in operation (Nov 2025)"),
        "Newman": ("replacement", None, "announced 2021, under way"),
        "T H Wharton": ("expansion", None, "proposed"),
        "Clark (NVE)": ("retirement", 2033, "regulatory testimony, 2033/34"),
        "Permian Basin": ("expansion", 2028, "FID 2025, online by 2028"),
        "JM Shafer Generating Station": ("replacement", None, "regulatory plan under review (2025)"),
        "Berkshire Hathaway Energy": ("retirement", 2029, "gas retirements through 2040"),
        "Southern Company": ("expansion", 2029, "turbine upgrades, 2029-2031"),
        "Duke Energy": ("expansion", 2025, "arrangement announced Apr 2025"),
        "Evergy": ("retirement", 2032, "2024 IRP preferred plan"),
        "Arizona Public Service": ("expansion", 2028, "expansion under way"),
    }
    srows = []
    for i, r in enumerate(sig.itertuples(), 1):
        key = r.plant if r.scope == "planta" else r.group
        stype, year, horizon_en = meta.get(key, ("expansion", None, ""))
        if r.scope == "setor":
            stype, year, horizon_en = "services market", None, "market context, 2025"
        n = mw = None
        if r.scope == "planta" and plant_id_by_name.get(r.plant) in hot_by_plant.index:
            h = hot_by_plant.loc[plant_id_by_name[r.plant]]
            n, mw = int(h["n"]), round(float(h["mw"]), 1)
        elif r.scope == "grupo" and r.group in hot_by_group.index:
            h = hot_by_group.loc[r.group]
            n, mw = int(h["n"]), round(float(h["mw"]), 1)
        srows.append({
            "signal_id": i,
            "plant_id": plant_id_by_name.get(r.plant) if r.scope == "planta" else "",
            "plant_name": r.plant if r.scope == "planta" else "",
            "group_name": r.group, "scope": r.scope, "type": stype,
            "signal_type_original": r.signal_type, "year": year,
            "units_affected": n, "mw_affected": mw,
            "description": r.description, "horizon": r.horizon, "horizon_en": horizon_en,
            "source_url": r.source, "implication": r.implication,
        })
    pd.DataFrame(srows).to_csv(OUT / "signals.csv", index=False)
    print(f"units.csv {len(u)} rows | plants_top30.csv {len(rows)} | signals.csv {len(srows)}")
    print("age x hours crossing:",
          int((u.zone_by_age & u.zone_by_hours).sum()), "stay |",
          int((u.zone_by_age & ~u.zone_by_hours).sum()), "leave |",
          int((~u.zone_by_age & u.zone_by_hours).sum()), "enter")


if __name__ == "__main__":
    main()
