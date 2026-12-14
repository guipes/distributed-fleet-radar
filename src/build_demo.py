"""
Step 5 — animated demo in D3.js. [SUPERSEDED on 2026-12-14]

This builder is v1, discarded by Guilherme ("very bad": it did not
tell the story, amateur visual, fast and confusing animation, and a
field of 1,912 circles that said nothing). The canonical builder is
src/build_demo_v2.py, which generates the same output/fase3/demo-animado.html
with another design (one legible form per scene, user pace, D3
vendored inline, zero external requests). This file stays only
as a record of v1; do not run.

Generates output/fase3/demo-animado.html: an animated narrative of ~30
seconds over the real data of the base, in 5 scenes (the fleet, age vs
hours, manufacturer, signals, ranking). Each point is a real unit;
colors, positions and counts come from the CSVs published by phases 1 to 3.
The file is self-contained, except for D3 v7 served by CDN.

Usage: python src/build_demo.py
"""

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import connect  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "output" / "fase3" / "demo-animado.html"

HTML = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Distributed Fleet Radar — animated demo</title>
<script src="https://cdn.jsdelivr.net/npm/d3@7"></script>
<style>
  body{background:#1b1734;color:#e5e7eb;font-family:system-ui,sans-serif;margin:0;padding:24px}
  .wrap{max-width:980px;margin:0 auto}
  h1{font-size:1.4rem;margin:0 0 2px} .sub{color:#b9b3d6;font-size:.9rem;margin-bottom:14px}
  #stat{font-size:2rem;font-weight:700;color:#fff;min-height:2.4rem}
  #scene-title{font-size:1.05rem;font-weight:600;color:#c8a5ff;margin-top:2px}
  #caption{color:#ddd8f0;font-size:.95rem;line-height:1.45;min-height:4.2rem;max-width:860px}
  svg{width:100%;height:auto;display:block}
  .controls{display:flex;gap:10px;align-items:center;margin-top:10px;flex-wrap:wrap}
  button{background:#2a2450;color:#e5e7eb;border:1px solid #453d75;border-radius:8px;
         padding:.45rem .9rem;cursor:pointer;font-size:.9rem}
  button:hover{background:#453d75}
  .pill{width:34px;height:8px;border-radius:4px;background:#2a2450;border:1px solid #453d75;padding:0}
  .pill.on{background:#8c41de}
  #bar{height:4px;background:#2a2450;border-radius:2px;margin-top:12px;overflow:hidden}
  #barfill{height:100%;width:0;background:#8c41de}
  .legend{display:flex;gap:14px;flex-wrap:wrap;font-size:.8rem;color:#b9b3d6;margin-top:8px}
  .legend i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px}
  @keyframes pulse{0%{opacity:.9}50%{opacity:.15}100%{opacity:.9}}
  .halo{animation:pulse 1.6s infinite}
  .barlabel{fill:#e5e7eb;font-size:13px} .barvalue{fill:#b9b3d6;font-size:12px}
  footer{color:#8f88ad;font-size:.8rem;margin-top:14px}
  .brandbar{height:5px;border-radius:3px;margin-bottom:18px;background:linear-gradient(90deg,#500a78 0 55%,#8c41de 55% 75%,#c8a5ff 75% 90%,#1db44c 90% 100%)}
</style></head><body><div class="wrap">
<div class="brandbar"></div>
<h1>Distributed Fleet Radar</h1>
<div class="sub">The North American gas turbine fleet in the 4 to 100 MW range, governed from public data (EIA-860 and EIA-923, 2024). Every dot is a real unit.</div>
<div id="stat"></div><div id="scene-title"></div><p id="caption"></p>
<svg id="viz" viewBox="0 0 960 470"></svg>
<div class="legend" id="legend"></div>
<div id="bar"><div id="barfill"></div></div>
<div class="controls">
  <button id="play">Pause</button><button id="restart">Restart</button>
  <span id="pills"></span>
</div>
<footer>Demo generated from the project’s governed dataset. Accumulated hours are an estimate with a declared premise (2024 capacity factor projected over the unit’s life).</footer>
</div>
<script>
const DATA = __DATA__;
const GROUPS = __GROUPS__;
const COLS = 64, CELL = 15, TOP = 6;
const svg = d3.select("#viz");
const AZ = {Z0:"#574f78", Z1:"#8f88ad", Z2:"#c8a5ff", Z3:"#e9dfff"};
const TZ = {0:"#453d75", 1:"#009999", 2:"#8c41de"};
const MAN = {GE:"#009999", ABB:"#8c41de", SIE:"#1db44c", OUT:"#c8a5ff", "":"#574f78"};
const pos = i => [(i % COLS) * CELL + CELL/2 + 2, Math.floor(i / COLS) * CELL + CELL/2 + TOP];
const rOf = d => 1.6 + Math.sqrt(d.m) * 0.32;

const dots = svg.append("g").selectAll("circle").data(DATA).join("circle")
  .attr("r", rOf).attr("fill", d => AZ[d.a]).attr("stroke", "none");
const halos = svg.append("g").selectAll("circle").data(DATA.filter(d => d.g)).join("circle")
  .attr("r", d => rOf(d) + 3.5).attr("fill", "none").attr("stroke", "#fff")
  .attr("stroke-width", 1.4).attr("opacity", 0).attr("class", "halo");
const barsG = svg.append("g").attr("opacity", 0);
const maxScore = d3.max(GROUPS, d => d.s);
const bars = barsG.selectAll("g").data(GROUPS).join("g")
  .attr("transform", (d, i) => `translate(60, ${30 + i * 52})`);
bars.append("rect").attr("height", 30).attr("rx", 4).attr("fill", "#8c41de")
  .attr("width", 0).attr("class", "barrect");
bars.append("text").attr("class", "barlabel").attr("x", 0).attr("y", -6).text(d => d.g);
bars.append("text").attr("class", "barvalue").attr("y", 20).attr("x", 6)
  .text(d => d.u + " un · " + d.mw.toLocaleString("en-US") + " MW");

function orderDots(keyFn, dur) {
  const order = DATA.map((d, i) => i).sort((a, b) => keyFn(DATA[a], DATA[b]));
  const rank = new Array(DATA.length);
  order.forEach((di, r) => rank[di] = r);
  dots.transition().duration(dur)
    .attr("cx", (d, i) => pos(rank[i])[0]).attr("cy", (d, i) => pos(rank[i])[1]);
  halos.transition().duration(dur)
    .attr("cx", (d, i) => pos(rank[DATA.indexOf(d)])[0])
    .attr("cy", (d, i) => pos(rank[DATA.indexOf(d)])[1]);
}
function setLegend(items) {
  d3.select("#legend").html(items.map(([c, t]) =>
    `<span><i style="background:${c}"></i>${t}</span>`).join(""));
}
function setStat(txt) { d3.select("#stat").text(txt); }

const T = [];
function later(fn, ms) { T.push(setTimeout(fn, ms)); }
function clearTimers() { T.forEach(clearTimeout); T.length = 0; }

const scenes = [
 { title: "Scene 1 — The addressable fleet", dur: 6000,
   stat: "1,912 units · 97.0 GW",
   caption: "The US Distributed fleet in operation: 1,912 units at 775 plants, 97.0 GW, held by 512 operator groups. Color is the age zone, from Z0 (up to 11 years) to Z3 (31 years or more). It is a mature fleet: 71% of units are over 20 years old.",
   legend: [["#574f78","Z0 · 0-11 years"],["#8f88ad","Z1 · 12-20"],["#c8a5ff","Z2 · 21-30"],["#e9dfff","Z3 · 31+"]],
   apply() {
     barsG.transition().duration(600).attr("opacity", 0);
     halos.transition().duration(600).attr("opacity", 0);
     orderDots((a, b) => a.a.localeCompare(b.a) || b.m - a.m, 1400);
     dots.transition().duration(1000).attr("fill", d => AZ[d.a]).attr("opacity", 1).attr("stroke", "none");
   } },
 { title: "Scene 2 — Age lies; hours count", dur: 9000,
   stat: "1,353 by age → 790 by hours",
   caption: "By age, 1,353 units would appear to be in the zone. Crossing the fleet with actual 2024 generation (EIA-923), 784 old units leave the first hours tier (781 are peakers that run little, plus 3 with no estimable hours); 221 heavy-use young units, marked with a white outline, enter. The reading is now two milestone tiers: 790 units at or past 24,000 estimated hours, the hot-gas-path mark (38.1 GW), and 533 of them at or past 48,000, the major-overhaul mark (23.6 GW).",
   legend: [["#009999","hot-gas-path tier · 24-48k hours"],["#8c41de","major-overhaul tier · 48k+"],["#453d75","below 24k hours"],["#ffffff","entered by hours"]],
   apply() {
     dots.transition().duration(1200)
       .attr("fill", d => (d.a === "Z2" || d.a === "Z3") ? AZ[d.a] : d3.color(AZ[d.a]).copy({opacity: .25}))
       .attr("opacity", d => (d.a === "Z2" || d.a === "Z3") ? 1 : .25);
     later(() => {
       dots.transition().duration(1600)
         .attr("fill", d => TZ[d.t]).attr("opacity", d => d.t >= 1 ? 1 : .18)
         .attr("stroke", d => (d.t >= 1 && (d.a === "Z0" || d.a === "Z1")) ? "#fff" : "none")
         .attr("stroke-width", 1.1);
     }, 2600);
   } },
 { title: "Scene 3 — Whose machines are these", dur: 7000,
   stat: "30% attributed · Siemens: 710 MW",
   caption: "At the top 30 plants in the ranking, researched one by one with cited sources, 30% of hot-set MW have an attributed manufacturer. The Siemens fleet is the minority: 8 units, 710 MW, all inherited Westinghouse machines. The rest is GE Vernova (7,868 MW) and ABB (1,045 MW). The service market in this segment is, in large part, the competitors’ fleet.",
   legend: [["#009999","GE Vernova"],["#8c41de","ABB (Alstom legacy)"],["#1db44c","Siemens (Westinghouse)"],["#574f78","not attributed"]],
   apply() {
     orderDots((a, b) => ((b.t >= 1) - (a.t >= 1))
       || (a.f || "z").localeCompare(b.f || "z") || b.m - a.m, 1600);
     dots.transition().duration(1200)
       .attr("fill", d => MAN[d.f || ""])
       .attr("opacity", d => d.t >= 1 ? 1 : .05)
       .attr("stroke", "none");
     later(() => { dots.filter(d => d.f === "SIE").transition().duration(500)
       .attr("r", d => rOf(d) + 2.2).transition().duration(700).attr("r", rOf); }, 2400);
   } },
 { title: "Scene 4 — What is already decided", dur: 7000,
   stat: "42 units under a forward signal",
   caption: "The dataset records 12 forward signals with sources, 6 at plant level, covering 42 hot units (pulsing outline). Johnsonville, #1 in the simple ranking, was only half retired: TVA retired 6 of its 16 legacy units in 2025 and installed their partial replacement, but on 7 November 2025 it decided to keep units 1-10 in continued operation. The plant is partially open again: the 10 kept units are life-extension and service candidates; only the 6 retired units are closed.",
   legend: [["#ffffff","under a plant-level signal"],["#009999","GE Vernova"],["#1db44c","Siemens"],["#574f78","not attributed"]],
   apply() {
     halos.transition().duration(800).attr("opacity", .9);
   } },
 { title: "Scene 5 — Where to concentrate", dur: 7000,
   stat: "Priority = hot set × MW",
   caption: "The final group ranking, weighting hot-set units by capacity: Midland Cogeneration Venture leads, followed by Duke Energy and Tennessee Valley Authority. This list, not the whole fleet, is what a digital-transformation and service agenda attacks first.",
   legend: [],
   apply() {
     halos.transition().duration(500).attr("opacity", 0);
     dots.transition().duration(900).attr("opacity", .06);
     barsG.transition().duration(600).attr("opacity", 1);
     bars.select(".barrect").transition().duration(1400).delay((d, i) => i * 130)
       .attr("width", d => d.s / maxScore * 620);
   } },
];

let idx = -1, playing = true, sceneTimer = null;
const total = scenes.reduce((a, s) => a + s.dur, 0);
let elapsedBefore = 0;
d3.select("#pills").selectAll("button").data(scenes).join("button")
  .attr("class", "pill").on("click", (e, d) => go(scenes.indexOf(d)));

function go(i) {
  clearTimers(); clearTimeout(sceneTimer);
  idx = i;
  const s = scenes[i];
  d3.select("#scene-title").text(s.title);
  d3.select("#caption").text(s.caption);
  setStat(s.stat); setLegend(s.legend);
  d3.selectAll(".pill").classed("on", (d, j) => j === i);
  s.apply();
  elapsedBefore = scenes.slice(0, i).reduce((a, x) => a + x.dur, 0);
  animateBar(s.dur);
  if (playing) sceneTimer = setTimeout(() => { if (idx < scenes.length - 1) go(idx + 1); else pause(); }, s.dur);
}
function animateBar(dur) {
  const start = elapsedBefore / total * 100, end = (elapsedBefore + dur) / total * 100;
  d3.select("#barfill").interrupt()
    .style("width", start + "%")
    .transition().duration(playing ? dur : 0).ease(d3.easeLinear).style("width", end + "%");
}
function pause() { playing = false; d3.select("#play").text("Resume"); clearTimeout(sceneTimer); animateBar(0); }
function resume() { playing = true; d3.select("#play").text("Pause"); go(idx < 0 ? 0 : idx); }
d3.select("#play").on("click", () => playing ? pause() : resume());
d3.select("#restart").on("click", () => { playing = true; d3.select("#play").text("Pause"); go(0); });
go(0);
</script></div></body></html>
"""


def main() -> None:
    con = connect()
    units = con.execute("SELECT * FROM units").df()
    hot = con.execute("SELECT plant_id, generator_id, manufacturer, siemens_fleet "
                      "FROM hot_units WHERE status = 'atribuida'").df()
    man = {}
    for _, r in hot.iterrows():
        m = str(r["manufacturer"])
        code = ("SIE" if r["siemens_fleet"] else
                "GE" if m.startswith("GE") else
                "ABB" if m.startswith("ABB") else "OUT")
        man[(r["plant_id"], r["generator_id"])] = code
    sig_plants = set(con.execute(
        "SELECT plant FROM signals WHERE scope = 'planta'").df()["plant"])
    plant_names = dict(con.execute(
        "SELECT plant_id, plant_name FROM units GROUP BY 1, 2").fetchall())
    records = []
    for _, r in units.iterrows():
        eoh = float(r["est_eoh"]) if pd.notna(r["est_eoh"]) else 0.0
        records.append({
            "s": r["state"], "a": r["age_zone"], "h": r["eoh_zone"],
            "t": 2 if eoh >= 48000 else 1 if eoh >= 24000 else 0,
            "m": round(float(r["nameplate_mw"]), 1),
            "f": man.get((r["plant_id"], r["generator_id"]), ""),
            "g": 1 if plant_names.get(r["plant_id"]) in sig_plants
                 and eoh >= 24000 else 0,
        })
    groups = con.execute(
        "SELECT operator_group g, COUNT(*) u, ROUND(SUM(nameplate_mw),0) mw, "
        "ROUND(SUM(nameplate_mw * CASE eoh_zone WHEN 'H2' THEN 2 ELSE 3 END),0) s "
        "FROM hot_units GROUP BY 1 ORDER BY 4 DESC LIMIT 8").df()
    group_list = [{"g": r["g"], "u": int(r["u"]), "mw": float(r["mw"]), "s": float(r["s"])}
                  for _, r in groups.iterrows()]
    html = (HTML.replace("__DATA__", json.dumps(records))
                .replace("__GROUPS__", json.dumps(group_list)))
    OUT.write_text(html)
    print(f"demo generated: {OUT} ({len(html)/1024:.0f} KB, {len(records)} units, "
          f"{sum(r['g'] for r in records)} sob sinal)")


if __name__ == "__main__":
    main()
