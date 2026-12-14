"""
Phase 3 — MCP server over the governed base.

Exposes the Fleet Radar as tools for any MCP client (Claude
Code, Cursor, the phase 3 agent): fleet summary, group ranking,
plant brief on demand and SQL query with the same guardrails as the
agent (SELECT only over the views). Stdio transport.

Usage: python src/mcp_server.py   (called by the MCP client, not directly)
Client configuration: command = .venv/bin/python, args = [src/mcp_server.py]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import connect, validate_sql  # noqa: E402
from briefs import group_brief, plant_brief  # noqa: E402
try:  # mcp 2.x: FastMCP virou MCPServer
    from mcp.server.mcpserver import MCPServer as _Server
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server

mcp = _Server("distributed-fleet-radar")


@mcp.tool()
def fleet_summary() -> str:
    """Executive summary of the base: total fleet, decision zone by hours,
    announced retirements, attribution coverage and Siemens fleet."""
    con = connect()
    total = con.execute("SELECT COUNT(*), COUNT(DISTINCT plant_id), ROUND(SUM(nameplate_mw)/1000,1) "
                        "FROM units").fetchone()
    hot = con.execute("SELECT COUNT(*), ROUND(SUM(nameplate_mw),0) FROM hot_units").fetchone()
    ret = con.execute("SELECT COUNT(*), ROUND(SUM(nameplate_mw),0) FROM units "
                      "WHERE planned_retirement_year IS NOT NULL").fetchone()
    att = con.execute("SELECT ROUND(SUM(nameplate_mw),0) FROM hot_units "
                      "WHERE status='atribuida'").fetchone()
    sie = con.execute("SELECT ROUND(SUM(nameplate_mw),0) FROM hot_units "
                      "WHERE siemens_fleet = true").fetchone()
    return (f"Frota Distributed (EIA-860/923 2024): {total[0]} unidades, {total[1]} plantas, "
            f"{total[2]} GW. Zona de decisão por horas (H2/H3): {hot[0]} unidades, {hot[1]:,.0f} MW. "
            f"Aposentadorias anunciadas: {ret[0]} unidades, {ret[1]:,.0f} MW. "
            f"MW quentes com fabricante atribuído: {att[0]:,.0f}. Frota Siemens identificada: {sie[0]:,.0f} MW.")


@mcp.tool()
def group_ranking(limit: int = 10) -> str:
    """Ranking of operator groups by priority in the decision zone
    (score = hours-zone weight x MW)."""
    con = connect()
    rows = con.execute(
        "SELECT operator_group, COUNT(*) units, ROUND(SUM(nameplate_mw),0) mw, "
        "ROUND(SUM(nameplate_mw * CASE eoh_zone WHEN 'H2' THEN 2 ELSE 3 END),0) score "
        "FROM hot_units GROUP BY 1 ORDER BY 4 DESC LIMIT ?", [limit]).fetchall()
    return "\n".join(f"{g}: {u} unidades, {mw:,.0f} MW, score {s:,.0f}"
                     for g, u, mw, s in rows)


@mcp.tool()
def brief(plant_or_group: str) -> str:
    """One-page opportunity brief for a plant (exact name from the
    base) or for an operator group."""
    con = connect()
    hit = con.execute("SELECT plant_id FROM hot_units WHERE plant_name = ? LIMIT 1",
                      [plant_or_group]).fetchone()
    if hit:
        return plant_brief(con, hit[0])
    hit = con.execute("SELECT 1 FROM hot_units WHERE operator_group = ? LIMIT 1",
                      [plant_or_group]).fetchone()
    if hit:
        return group_brief(con, plant_or_group)
    return f"'{plant_or_group}' não encontrado entre plantas com unidades quentes nem grupos."


@mcp.tool()
def query_fleet(sql: str) -> str:
    """Read-only SQL query over the views units, hot_units,
    signals, service_holders and attribution. A single SELECT query;
    any write is rejected by the guardrails."""
    safe = validate_sql(sql)
    con = connect()
    df = con.execute(safe).df()
    return df.to_string(index=False)[:6000]


if __name__ == "__main__":
    mcp.run()
