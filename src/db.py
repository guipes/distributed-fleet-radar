"""
Access layer of phase 3 — unified views over the governed base.

Exposes the project's tables as views of an in-memory DuckDB, so that the
agent, the briefs, the evals and the MCP server read exactly the same
numbers as the panel. Nothing here alters the base: read-only connection
over the files published by phases 1 and 2.

Views:
  units           all 1,912 enriched units (zones by age and hours)
  hot_units       the 695 units in H2/H3 (researched hot set),
                  with manufacturer when attributed
  signals         forward signals record (12)
  service_holders service holder per plant of the top 30
  attribution     attribution reference table (tranches 1 and 2)
"""

import re
from pathlib import Path

import duckdb

BASE = Path(__file__).resolve().parent.parent

VIEWS = {
    "units": BASE / "output" / "fase2" / "unidades-enriquecidas.csv",
    "hot_units": BASE / "output" / "fase2" / "unidades-atribuidas.csv",
    "signals": BASE / "data" / "processed" / "forward_signals.csv",
    "service_holders": BASE / "data" / "processed" / "service_holders.csv",
    "attribution": BASE / "data" / "processed" / "plant_attribution.csv",
}

SCHEMA_DOC = """Available tables (read-only):
- units(plant_id, generator_id, plant_name, state, operator_legal_name, operator_group,
  prime_mover, nameplate_mw, operating_year, age_years, planned_retirement_year,
  majority_owner, capacity_factor_2024, cf_capped, est_eoh, eoh_zone, age_zone,
  peaker_flag)
  eoh_zone: H0 <16k hours, H1 16-32k, H2 32-48k, H3 >=48k. Published reading
  (14 Dec 2026) in two milestone bands over est_eoh: >=24k (hot gas path,
  790 units) and >=48k (major overhaul, 533); the single 32k cut (H2/H3)
  was retired as a zone and H2/H3 remains as the researched hot set.
  cf_capped: raw CF passed 1.0 and was clipped at the ceiling; in these units
  est_eoh is a ceiling (age x 8,760). peaker_flag: Z2/Z3 with est_eoh <24k,
  wear from starts not measured.
  age_zone: Z0 0-11, Z1 12-20, Z2 21-30, Z3 31+ years.
- hot_units: same columns as units, only the units in H2/H3, plus manufacturer,
  model, confidence, siemens_fleet (true = Siemens/Westinghouse fleet), status.
- signals(scope, group, plant, signal_type, description, horizon, source, implication)
- service_holders(plant_id, plant_name, operator_group, service_holder, holder_type,
  scope, source_url, note, status, researched_on)
- attribution(plant_id, plant_name, manufacturer, model, confidence, siemens_fleet,
  source_url, note, status, tranche)"""

_FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|attach|copy|pragma|install|load|call)\b",
    re.IGNORECASE)


def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(":memory:")
    for name, path in VIEWS.items():
        con.execute(f"CREATE VIEW {name} AS SELECT * FROM read_csv_auto('{path}')")
    return con


def validate_sql(sql: str) -> str:
    """Guardrail: accepts a single SELECT query over the known views."""
    s = sql.strip().rstrip(";")
    if ";" in s:
        raise ValueError("one query at a time")
    if not re.match(r"(?is)^\s*(select|with)\b", s):
        raise ValueError("only SELECT is allowed")
    if _FORBIDDEN.search(s):
        raise ValueError("command outside the read scope detected")
    used = set(re.findall(r"(?i)\bfrom\s+([a-z_]+)|\bjoin\s+([a-z_]+)", s))
    tables = {t for pair in used for t in pair if t}
    ctes = {m.lower() for m in re.findall(r"(?i)\b([a-z_][a-z0-9_]*)\s+as\s*\(", s)}
    unknown = tables - set(VIEWS) - ctes
    if unknown:
        raise ValueError(f"tables outside the allowed views: {sorted(unknown)}")
    return s
