"""
Phase 3 — generator of one-page opportunity briefs.

Deterministic, no LLM: each brief is assembled from the governed numbers of
the base (hot units of the plant, manufacturer, service holder, signals,
retirements). If the data does not exist, the brief says it does not exist.
Generates briefs of the 12 plants with the most MW in H2/H3 and of the 5 groups of highest
priority, plus an index.

Usage: python src/briefs.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import connect  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "output" / "fase3" / "briefs"
ZW = {"H2": 2, "H3": 3}


def plant_brief(con, plant_id: int) -> str:
    rows = con.execute(
        "SELECT * FROM hot_units WHERE plant_id = ?", [plant_id]).df()
    head = rows.iloc[0]
    mw = rows["nameplate_mw"].sum()
    att = con.execute("SELECT * FROM attribution WHERE plant_id = ?",
                      [plant_id]).df()
    svc = con.execute("SELECT * FROM service_holders WHERE plant_id = ?",
                      [plant_id]).df()
    sig = con.execute("SELECT * FROM signals WHERE plant = ?",
                      [head["plant_name"]]).df()
    rets = rows.dropna(subset=["planned_retirement_year"])
    all_units = con.execute("SELECT est_eoh FROM units WHERE plant_id = ?",
                            [plant_id]).df()
    n_tier1 = int((all_units["est_eoh"] >= 24_000).sum())
    n_tier2 = int((all_units["est_eoh"] >= 48_000).sum())
    lines = [
        f"# Opportunity brief — {head['plant_name']} ({head['state']})",
        "",
        f"**Operator:** {head['operator_group']} · **Majority owner (hot units):** "
        f"{rows['majority_owner'].mode().iat[0]}",
        f"**Units in the researched hot set (H2/H3):** {len(rows)} · **Capacity:** {mw:,.0f} MW · "
        f"**Average age:** {rows['age_years'].mean():.0f} years · "
        f"**Average capacity factor 2024:** {rows['capacity_factor_2024'].mean():.2f}",
        f"**Milestone tiers of the plant (all {len(all_units)} units):** {n_tier1} with 24,000 "
        f"estimated EOH or more (hot gas path) · {n_tier2} with 48,000 or more (major overhaul). "
        f"Reading of 14 Dec 2026, docs/service-window.md.",
    ]
    if len(sig):
        s0 = sig.iloc[0]
        lines.append(f"**Plant signal:** {s0['signal_type']} ({s0['horizon']}).")
    lines += [
        "",
        "## Units",
        "",
        "| Unit | MW | Year | Age | Est. EOH | Zone | Retirement |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for _, r in rows.sort_values("est_eoh", ascending=False).iterrows():
        ret = "" if r["planned_retirement_year"] != r["planned_retirement_year"] else int(r["planned_retirement_year"])
        lines.append(f"| {r['generator_id']} | {r['nameplate_mw']:.0f} | {int(r['operating_year'])} "
                     f"| {int(r['age_years'])} | {r['est_eoh']:,.0f} | {r['eoh_zone']} | {ret} |")
    lines += ["", "## Manufacturer", ""]
    if len(att) and att.iloc[0]["status"] == "atribuida":
        a = att.iloc[0]
        fleet = "Siemens fleet" if a["siemens_fleet"] is True else "competitor fleet"
        lines.append(f"{a['manufacturer']} — {a['model']} (confidence {a['confidence']}, {fleet}).")
        lines.append(f"Source: {a['source_url']}")
    elif len(att):
        lines.append(f"Researched and not attributed: {att.iloc[0]['note']}")
    else:
        lines.append("Not researched in this attribution round.")
    lines += ["", "## Service today", ""]
    if len(svc) and svc.iloc[0]["status"] in ("localizado", "evidencia parcial"):
        s = svc.iloc[0]
        lines.append(f"**{s['service_holder']}** ({s['holder_type']}). {s['note']}")
    else:
        lines.append("Holder not located in a public source (research of 12 Dec 2026).")
    lines += ["", "## Signals", ""]
    if len(sig):
        for _, s in sig.iterrows():
            lines.append(f"- **{s['signal_type']}** ({s['horizon']}): {s['implication']}")
    else:
        lines.append("No plant signal recorded.")
    if len(rets):
        lines += ["", f"**Announced retirements at the plant:** {len(rets)} units, "
                      f"{rets['nameplate_mw'].sum():,.0f} MW."]
    lines += ["", "---",
              "Brief generated from the governed base of the Distributed Fleet Radar (EIA-860/923 2024). "
              "Hours are an estimate with a declared premise; see docs/service-window.md."]
    return "\n".join(lines) + "\n"


def group_brief(con, group: str) -> str:
    rows = con.execute("SELECT * FROM hot_units WHERE operator_group = ?",
                       [group]).df()
    rows = rows.assign(score=rows["eoh_zone"].map(ZW) * rows["nameplate_mw"])
    sig = con.execute("SELECT * FROM signals WHERE \"group\" = ?", [group]).df()
    grp_units = con.execute("SELECT est_eoh FROM units WHERE operator_group = ?",
                            [group]).df()
    n_tier1 = int((grp_units["est_eoh"] >= 24_000).sum())
    n_tier2 = int((grp_units["est_eoh"] >= 48_000).sum())
    lines = [
        f"# Opportunity brief — {group}",
        "",
        f"**Units in the researched hot set (H2/H3):** {len(rows)} in {rows['plant_id'].nunique()} plants · "
        f"**Capacity:** {rows['nameplate_mw'].sum():,.0f} MW · "
        f"**Priority score (zone × MW):** {rows['score'].sum():,.0f} · "
        f"**Average age:** {rows['age_years'].mean():.0f} years",
        f"**Milestone tiers of the group (all {len(grp_units)} units):** {n_tier1} with 24,000 "
        f"estimated EOH or more (hot gas path) · {n_tier2} with 48,000 or more (major overhaul). "
        f"Reading of 14 Dec 2026, docs/service-window.md.",
        "",
        "## Plants with hot units",
        "",
        "| Plant | State | Units | MW | Attributed manufacturer |",
        "| --- | --- | --- | --- | --- |",
    ]
    for (pid, pname, st), sub in rows.groupby(["plant_id", "plant_name", "state"]):
        mans = sub["manufacturer"].dropna().unique()
        lines.append(f"| {pname} | {st} | {len(sub)} | {sub['nameplate_mw'].sum():,.0f} | "
                     f"{'; '.join(mans) if len(mans) else 'not attributed'} |")
    lines += ["", "## Group signals", ""]
    if len(sig):
        for _, s in sig.iterrows():
            lines.append(f"- **{s['signal_type']}**: {s['implication']}")
    else:
        lines.append("No group signal recorded.")
    lines += ["", "---",
              "Brief generated from the governed base of the Distributed Fleet Radar (EIA-860/923 2024)."]
    return "\n".join(lines) + "\n"


def slug(text: str) -> str:
    return "".join(c if c.isalnum() else "-" for c in text.lower()).strip("-")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    con = connect()
    top_plants = con.execute(
        "SELECT plant_id, plant_name, SUM(nameplate_mw) mw FROM hot_units "
        "GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 12").fetchall()
    top_groups = con.execute(
        "SELECT operator_group, SUM(nameplate_mw * CASE eoh_zone WHEN 'H2' THEN 2 ELSE 3 END) s "
        "FROM hot_units GROUP BY 1 ORDER BY 2 DESC LIMIT 5").fetchall()
    index = ["# Opportunity briefs — index", ""]
    for pid, pname, mw in top_plants:
        f = OUT / f"plant-{pid}-{slug(pname)}.md"
        f.write_text(plant_brief(con, pid))
        index.append(f"- [Plant: {pname}]({f.name}) — {mw:,.0f} MW in the hot set (H2/H3)")
    for gname, _ in top_groups:
        f = OUT / f"group-{slug(gname)}.md"
        f.write_text(group_brief(con, gname))
        index.append(f"- [Group: {gname}]({f.name})")
    (OUT / "index.md").write_text("\n".join(index) + "\n")
    print(f"{len(top_plants)} plant briefs and {len(top_groups)} group briefs in {OUT}")


if __name__ == "__main__":
    main()
