"""
Animated demo v2 — rebuilt from scratch (decision of 2026-12-14).

Guilherme judged v1 "very bad" in every dimension: it did not tell
the story, amateur visual with a prototype look, fast and confusing
animation — "a bunch of circles that say absolutely nothing".

This version changes the design, not the data:
- No dot field as the main device. Each scene has ONE
  legible form that carries the fact: tile map by state, before/after
  waterfall, milestone ruler, timeline, scenario bars,
  counters.
- Story first: the headline of each scene states the point in plain
  words; read in order, the six headlines tell the story alone.
- User pace: main navigation is manual (previous/next,
  scene list); autoplay, when on, holds each scene for
  9 seconds; transitions of ~1 s, with easing, animating only the change.
- Single self-contained file: D3 v7 is vendored inline
  from src/vendor/d3.v7.min.js. ZERO external requests (v1
  depended on the CDN and broke in the panel's capture environment with
  "d3 is not defined", leaving the stage empty).

All aggregates are computed from the governed files and checked
by asserts against the project's reconciled totals; if a total does not
close, the build fails instead of generating the demo.

Usage: python src/build_demo_v2.py
Output: output/fase3/demo-animado.html
"""

import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "output" / "fase3" / "demo-animado.html"
D3_FILE = BASE / "src" / "vendor" / "d3.v7.min.js"


def build_data() -> dict:
    u = pd.read_csv(BASE / "output/fase2/unidades-enriquecidas.csv")
    sig = pd.read_csv(BASE / "data/processed/forward_signals.csv")
    states = pd.read_csv(BASE / "output/fase2/frota-por-estado.csv")
    scen = json.loads((BASE / "output/fase2/cenario-dolar-resumo-ate2029.json")
                      .read_text())["base"]

    age = u["age_zone"].isin(["Z2", "Z3"])
    h24 = u["est_eoh"] >= 24000
    h48 = u["est_eoh"] >= 48000
    d = {
        "units": int(len(u)),
        "plants": int(u["plant_name"].nunique()),
        "groups": int(u["operator_group"].nunique()),
        "gw": round(float(u["nameplate_mw"].sum()) / 1000, 1),
        "age_zone": int(age.sum()),
        "h24": int(h24.sum()),
        "h48": int(h48.sum()),
        "both": int((age & h24).sum()),
        "age_only": int((age & ~h24).sum()),
        "hours_only": int((~age & h24).sum()),
        "neither": int((~age & ~h24).sum()),
        "below24": int((~h24).sum()),
        "mid": int((h24 & ~h48).sum()),
        "mw_h24": int(round(u.loc[h24, "nameplate_mw"].sum())),
        "mw_h48": int(round(u.loc[h48, "nameplate_mw"].sum())),
        "peaker_n": int(u["peaker_flag"].sum()),
        "peaker_median": int(u.loc[u["peaker_flag"],
                                   "est_hours_per_year"].median()),
        "states": [{"st": r.state, "units": int(r.total_units),
                    "mw": int(round(r.total_mw))}
                   for r in states.itertuples()],
    }

    plant_signals = sig[sig["scope"] == "planta"]["plant"].tolist()
    m = u[u["plant_name"].isin(plant_signals) & h24]
    d["signal_plants"] = len(plant_signals)
    d["signal_units"] = int(len(m))
    d["signal_mw"] = int(round(m["nameplate_mw"].sum()))

    years = []
    for y in (2027, 2028, 2029):
        agg = {"y": y, "units": 0, "mw": 0, "lo": 0.0, "mid": 0.0, "hi": 0.0,
               "hgpi": scen[f"HGPI|{y}"]["units"],
               "major": scen[f"MAJOR|{y}"]["units"]}
        for ev in ("HGPI", "MAJOR"):
            cell = scen[f"{ev}|{y}"]
            agg["units"] += cell["units"]
            agg["mw"] += cell["mw"]
            agg["lo"] += cell["lo"] / 1e6
            agg["mid"] += cell["mid"] / 1e6
            agg["hi"] += cell["hi"] / 1e6
        years.append({k: (round(v, 1) if isinstance(v, float) else v)
                      for k, v in agg.items()})
    tot = {"units": sum(y["units"] for y in years),
           "mw": sum(y["mw"] for y in years),
           "lo": round(sum(y["lo"] for y in years), 1),
           "mid": round(sum(y["mid"] for y in years), 1),
           "hi": round(sum(y["hi"] for y in years), 1)}
    hgpi = sum(scen[f"HGPI|{y}"]["units"] for y in (2027, 2028, 2029))
    major = sum(scen[f"MAJOR|{y}"]["units"] for y in (2027, 2028, 2029))
    d["scenario"] = {"years": years, "total": tot,
                     "hgpi": hgpi, "major": major}

    # Reconciliation: the totals the demo shows must close with the base.
    checks = [
        (d["units"], 1912, "units"),
        (d["plants"], 775, "plants"),
        (d["groups"], 512, "groups"),
        (d["age_zone"], 1353, "age zone"),
        (d["h24"], 790, "24k tier"),
        (d["h48"], 533, "48k tier"),
        (d["both"], 569, "crossing: both"),
        (d["age_only"], 784, "crossing: age only"),
        (d["hours_only"], 221, "crossing: hours only"),
        (d["neither"], 338, "crossing: neither"),
        (d["signal_units"], 42, "units under a plant signal"),
        (tot["units"], 98, "scenario: units 2027-29"),
        (tot["mw"], 4868, "scenario: MW 2027-29"),
        (hgpi, 53, "scenario: HGPI events"),
        (major, 45, "scenario: major overhaul events"),
    ]
    for got, want, label in checks:
        assert got == want, f"{label}: base says {got}, reconciled is {want}"
    assert abs(tot["mid"] - 230.0) < 0.2, f"base scenario: {tot['mid']}"
    assert abs(tot["lo"] - 134.1) < 0.2, f"low scenario: {tot['lo']}"
    assert abs(tot["hi"] - 351.4) < 0.2, f"high scenario: {tot['hi']}"
    return d


HTML_HEAD = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Distributed Fleet Radar — animated demo</title>
<style>
  :root{
    --ink:#1b1734; --paper:#efeaf8; --muted:#b9b3d6; --faint:#8f88ad;
    --deep:#500a78; --vivid:#8c41de; --lilac:#c8a5ff; --green:#1db44c;
    --petrol:#009999; --line:#3a3363; --panel:#241e47;
  }
  *{box-sizing:border-box}
  body{background:var(--ink);color:var(--paper);margin:0;
       font-family:"Helvetica Neue",Helvetica,Arial,"Liberation Sans",sans-serif;
       -webkit-font-smoothing:antialiased}
  .wrap{max-width:1240px;margin:0 auto;padding:36px 40px 28px}
  .brandbar{height:6px;border-radius:3px;margin-bottom:30px;
    background:linear-gradient(90deg,var(--deep) 0 55%,var(--vivid) 55% 75%,
    var(--lilac) 75% 90%,var(--green) 90% 100%)}
  .kicker{font-size:13px;letter-spacing:.22em;color:var(--lilac);
    text-transform:uppercase;margin:0 0 10px}
  .product{font-size:13px;letter-spacing:.22em;color:var(--faint);
    text-transform:uppercase;margin:0 0 26px}
  h1{font-size:37px;line-height:1.18;font-weight:650;margin:0 0 12px;
    max-width:940px;min-height:88px}
  .caption{font-size:17px;line-height:1.5;color:var(--muted);
    max-width:880px;margin:0;min-height:78px}
  .fade{transition:opacity .45s ease}
  svg{width:100%;height:auto;display:block;margin-top:10px}
  .controls{display:flex;align-items:center;gap:18px;margin-top:18px;
    padding-top:18px;border-top:1px solid var(--line);flex-wrap:wrap}
  button{background:transparent;color:var(--paper);border:1px solid var(--line);
    border-radius:8px;padding:9px 18px;cursor:pointer;font-size:15px;
    font-family:inherit}
  button:hover{border-color:var(--lilac);color:#fff}
  button:disabled{opacity:.35;cursor:default}
  button.primary{background:var(--deep);border-color:var(--deep)}
  button.primary:hover{background:var(--vivid);border-color:var(--vivid)}
  .scenelist{display:flex;gap:4px;flex:1;justify-content:center;flex-wrap:wrap}
  .scenelist button{border:none;padding:8px 12px;font-size:14px;color:var(--muted);
    border-radius:8px}
  .scenelist button:hover{color:#fff}
  .scenelist button.on{color:#fff;background:var(--panel);
    box-shadow:inset 0 -2px 0 var(--vivid)}
  .progress{display:flex;gap:6px;margin-top:16px}
  .progress i{flex:1;height:4px;border-radius:2px;background:var(--line)}
  .progress i.on{background:var(--vivid)}
  footer{color:var(--faint);font-size:13px;line-height:1.55;margin-top:16px;
    max-width:940px}
  .scenetitle{font-size:13px;letter-spacing:.18em;color:var(--faint);
    text-transform:uppercase}
</style></head><body><div class="wrap">
<div class="brandbar"></div>
<p class="product">Distributed Fleet Radar</p>
<p class="kicker fade" id="kicker"></p>
<h1 class="fade" id="headline"></h1>
<p class="caption fade" id="caption"></p>
<svg id="stage" viewBox="0 0 1160 560" role="img"></svg>
<div class="progress" id="progress"></div>
<div class="controls">
  <button id="prev">&larr; Previous</button>
  <div class="scenelist" id="scenelist"></div>
  <button id="next" class="primary">Next &rarr;</button>
  <button id="play">Play</button>
</div>
<footer>Built from the project&rsquo;s governed dataset. Sources: EIA-860 and
EIA-923 (2024); TVA environmental assessment, November 2025. Accumulated hours
are estimates on a declared premise: the 2024 capacity factor, capped at 100%,
projected over each unit&rsquo;s life. Dollar values appear only in the scene
labelled SCENARIO.</footer>
</div>
<script>/*__D3__*/</script>
<script>
/*__APP__*/
</script>
</div></body></html>
"""


APP_JS = r"""
const D = __DATA__;
const svg = d3.select("#stage");
const W = 1160, H = 560;
const C = {deep:"#500a78", vivid:"#8c41de", lilac:"#c8a5ff", green:"#1db44c",
           petrol:"#009999", paper:"#efeaf8", muted:"#b9b3d6",
           faint:"#8f88ad", line:"#3a3363", panel:"#241e47",
           dim:"#574f78", track:"#2a2450"};
const fmt = n => Math.round(n).toLocaleString("en-US");
const ease = d3.easeCubicInOut;

function countUp(el, target, dur, format) {
  const o = {v: 0};
  el.transition().duration(dur).ease(d3.easeCubicOut)
    .tween("n", () => t => { o.v = target * t; el.text(format(o.v)); });
}

/* ---------------- Scene 1 — tile-grid map of the fleet ---------------- */
const GRID = {AK:[0,0],ME:[11,0],WA:[0,1],ID:[1,1],MT:[2,1],ND:[3,1],MN:[4,1],
  WI:[5,1],MI:[6,1],NY:[9,1],VT:[10,1],NH:[11,1],OR:[0,2],NV:[1,2],WY:[2,2],
  SD:[3,2],IA:[4,2],IL:[5,2],IN:[6,2],OH:[7,2],PA:[8,2],NJ:[9,2],CT:[10,2],
  MA:[11,2],CA:[0,3],UT:[1,3],CO:[2,3],NE:[3,3],MO:[4,3],KY:[5,3],WV:[6,3],
  VA:[7,3],MD:[8,3],DE:[9,3],RI:[11,3],AZ:[1,4],NM:[2,4],KS:[3,4],AR:[4,4],
  TN:[5,4],NC:[6,4],SC:[7,4],DC:[9,4],OK:[3,5],LA:[4,5],MS:[5,5],AL:[6,5],
  GA:[7,5],HI:[0,6],TX:[3,6],FL:[8,6]};

function sceneMap(g) {
  const byState = {}; D.states.forEach(s => byState[s.st] = s);
  const cell = 62, tile = 54, ox = 26, oy = 22;
  const col = d3.scaleLinear().domain([0, 7500, 15000])
    .range(["#1e1140", "#500a78", "#8c41de"])
    .interpolate(d3.interpolateRgb).clamp(true);
  const tiles = g.selectAll("g.tile").data(Object.keys(GRID)).join("g")
    .attr("class", "tile").attr("opacity", 0)
    .attr("transform", d => `translate(${ox + GRID[d][0]*cell},${oy + GRID[d][1]*cell})`);
  tiles.append("rect").attr("width", tile).attr("height", tile).attr("rx", 9)
    .attr("fill", d => byState[d] ? col(byState[d].mw) : "#150e2e")
    .attr("stroke", d => byState[d] ? "none" : C.line).attr("stroke-width", 1);
  tiles.append("text").attr("x", tile/2).attr("text-anchor", "middle")
    .attr("y", d => (byState[d] && byState[d].mw >= 4000) ? tile/2 - 3 : tile/2 + 5)
    .attr("font-size", 15).attr("font-weight", 650)
    .attr("fill", d => byState[d] ? "#fff" : C.faint).text(d => d);
  tiles.filter(d => byState[d] && byState[d].mw >= 4000)
    .append("text").attr("x", tile/2).attr("text-anchor", "middle")
    .attr("y", tile/2 + 14).attr("font-size", 10.5).attr("fill", "#e9dfff")
    .text(d => (byState[d].mw / 1000).toFixed(1) + " GW");
  const grad = g.append("g").attr("transform", `translate(${ox},492)`);
  const defs = svg.append("defs");
  const lg = defs.append("linearGradient").attr("id", "mwgrad");
  lg.append("stop").attr("offset", "0%").attr("stop-color", "#1e1140");
  lg.append("stop").attr("offset", "50%").attr("stop-color", "#500a78");
  lg.append("stop").attr("offset", "100%").attr("stop-color", "#8c41de");
  grad.append("rect").attr("width", 240).attr("height", 10).attr("rx", 5)
    .attr("fill", "url(#mwgrad)");
  grad.append("text").attr("y", 30).attr("font-size", 12.5).attr("fill", C.faint)
    .text("Nameplate MW per state — Texas 14,762 · California 11,849 · Illinois 4,804");
  const stats = [[D.units, "units in operation"], [D.gw.toFixed(1) + " GW", "nameplate capacity"],
                 [D.plants, "plants"], [D.groups, "operator groups"]];
  const sg = g.append("g").attr("transform", "translate(852,58)");
  stats.forEach((s, i) => {
    const row = sg.append("g").attr("transform", `translate(0,${i*118})`).attr("opacity", 0);
    const num = row.append("text").attr("font-size", 54).attr("font-weight", 650)
      .attr("fill", C.paper).text("0");
    row.append("text").attr("y", 30).attr("font-size", 15).attr("fill", C.muted).text(s[1]);
    row.node()._num = num; row.node()._val = s[0];
    row.node()._txt = typeof s[0] === "number";
  });
  return () => {
    tiles.transition().duration(600).ease(ease)
      .delay(d => GRID[d][0] * 45 + GRID[d][1] * 20).attr("opacity", 1);
    sg.selectAll("g").transition().duration(500).delay((d, i) => 350 + i * 160)
      .attr("opacity", 1).on("start", function() {
        const v = this._val;
        if (this._txt) countUp(this._num, v, 900, fmt); else this._num.text(v);
      });
  };
}

/* ---------------- Scene 2 — waterfall: age reading to hours reading ---- */
function sceneWaterfall(g) {
  const x0 = 348, x1 = 1128;
  const xs = d3.scaleLinear().domain([0, 1500]).range([x0, x1]);
  const rows = [
    {y: 64,  from: 0,   to: D.age_zone, color: C.vivid, name: "Age reading",
     detail: "21 years or more (zones Z2 + Z3)", val: fmt(D.age_zone)},
    {y: 178, from: D.both, to: D.age_zone, color: C.dim, name: "Leave the list",
     detail: "old, but below 24,000 estimated hours", val: "−" + fmt(D.age_only)},
    {y: 292, from: D.both, to: D.h24, color: C.petrol, name: "Enter the list",
     detail: "young, but at or past 24,000 estimated hours", val: "+" + fmt(D.hours_only)},
    {y: 406, from: 0,   to: D.h24, color: C.petrol, name: "Hours reading",
     detail: "at or past 24,000 estimated hours", val: fmt(D.h24)},
  ];
  g.append("line").attr("x1", x0).attr("x2", x0).attr("y1", 44).attr("y2", 486)
    .attr("stroke", C.line).attr("stroke-width", 1);
  [[D.age_zone, 120, 178], [D.both, 234, 292], [D.h24, 348, 406]].forEach(c => {
    g.append("line").attr("x1", xs(c[0])).attr("x2", xs(c[0]))
      .attr("y1", c[1]).attr("y2", c[2]).attr("stroke", C.faint)
      .attr("stroke-dasharray", "3 4").attr("stroke-width", 1);
  });
  rows.forEach((r, i) => {
    const row = g.append("g");
    row.append("text").attr("x", x0 - 22).attr("y", r.y + 24)
      .attr("text-anchor", "end").attr("font-size", 17).attr("font-weight", 600)
      .attr("fill", C.paper).text(r.name);
    row.append("text").attr("x", x0 - 22).attr("y", r.y + 46)
      .attr("text-anchor", "end").attr("font-size", 13.5).attr("fill", C.muted)
      .text(r.detail);
    const bar = row.append("rect").attr("x", xs(r.from)).attr("y", r.y)
      .attr("height", 56).attr("rx", 6).attr("fill", r.color).attr("width", 0);
    const val = row.append("text").attr("x", xs(r.to) + 16).attr("y", r.y + 37)
      .attr("font-size", 25).attr("font-weight", 650).attr("fill", C.paper)
      .attr("opacity", 0).text(r.val);
    r._bar = bar; r._val = val; r._w = xs(r.to) - xs(r.from);
  });
  g.append("text").attr("x", x0).attr("y", 524).attr("font-size", 13.5)
    .attr("fill", C.faint).text("Units — " + fmt(D.both) + " are in both readings; "
      + fmt(D.neither) + " are in neither.");
  return () => {
    rows.forEach((r, i) => {
      r._bar.transition().duration(850).ease(ease).delay(i * 240).attr("width", r._w);
      r._val.transition().duration(400).delay(i * 240 + 550).attr("opacity", 1);
    });
  };
}

/* ---------------- Scene 3 — the two milestone marks ------------------- */
function sceneMarks(g) {
  const x0 = 40, x1 = 1120, y = 216, h = 66;
  const xs = d3.scaleLinear().domain([0, 60000]).range([x0, x1]);
  const segs = [
    {to: 24000, color: "#383064", label: "below 24,000 h", n: D.below24},
    {to: 48000, color: C.petrol, label: "24,000 to 48,000 h", n: D.mid},
    {to: 60000, color: C.vivid, label: "48,000 h and over", n: D.h48},
  ];
  let prev = 0;
  segs.forEach((s, i) => {
    s._x = xs(prev); s._w = xs(s.to) - xs(prev); prev = s.to;
    const seg = g.append("g");
    s._rect = seg.append("rect").attr("x", s._x).attr("y", y).attr("height", h)
      .attr("fill", s.color).attr("width", 0);
    s._t1 = seg.append("text").attr("x", s._x + s._w/2).attr("y", y + 30)
      .attr("text-anchor", "middle").attr("font-size", 21).attr("font-weight", 650)
      .attr("fill", "#fff").attr("opacity", 0).text(fmt(s.n) + " units");
    s._t2 = seg.append("text").attr("x", s._x + s._w/2).attr("y", y + 52)
      .attr("text-anchor", "middle").attr("font-size", 13.5).attr("fill", "#e9dfff")
      .attr("opacity", 0).text(s.label);
  });
  const marks = [
    {v: 24000, big: "24,000 h", name: "hot-gas-path inspection",
     sub: fmt(D.h24) + " units at or past this mark"},
    {v: 48000, big: "48,000 h", name: "major overhaul",
     sub: fmt(D.h48) + " units at or past this mark"},
  ];
  marks.forEach(mk => {
    const mg = g.append("g").attr("opacity", 0);
    mg.append("line").attr("x1", xs(mk.v)).attr("x2", xs(mk.v))
      .attr("y1", 128).attr("y2", y + h + 14).attr("stroke", C.lilac)
      .attr("stroke-width", 1.5);
    mg.append("text").attr("x", xs(mk.v)).attr("y", 62).attr("text-anchor", "middle")
      .attr("font-size", 27).attr("font-weight", 650).attr("fill", C.paper).text(mk.big);
    mg.append("text").attr("x", xs(mk.v)).attr("y", 88).attr("text-anchor", "middle")
      .attr("font-size", 15.5).attr("fill", C.lilac).text(mk.name);
    mg.append("text").attr("x", xs(mk.v)).attr("y", 110).attr("text-anchor", "middle")
      .attr("font-size", 13.5).attr("fill", C.muted).text(mk.sub);
    mk._g = mg;
  });
  const call = g.append("g").attr("opacity", 0);
  call.append("rect").attr("x", x0).attr("y", 348).attr("width", x1 - x0)
    .attr("height", 158).attr("rx", 12).attr("fill", C.panel);
  call.append("text").attr("x", x0 + 30).attr("y", 392).attr("font-size", 19)
    .attr("font-weight", 600).attr("fill", C.paper)
    .text("Hours alone understate the peakers");
  [[fmt(D.peaker_n) + " units in the age zone are peakers: they run a median of "
     + fmt(D.peaker_median) + " hours a year."],
   ["Manufacturers also count starts toward wear. Public data records no starts,"],
   ["so for these units the hours reading is a floor, not the full count."]
  ].forEach((line, i) => {
    call.append("text").attr("x", x0 + 30).attr("y", 424 + i * 26)
      .attr("font-size", 15.5).attr("fill", C.muted).text(line[0]);
  });
  return () => {
    segs.forEach((s, i) => {
      s._rect.transition().duration(800).ease(ease).delay(i * 200).attr("width", s._w);
      [s._t1, s._t2].forEach(t => t.transition().duration(400)
        .delay(i * 200 + 500).attr("opacity", 1));
    });
    marks.forEach((mk, i) => mk._g.transition().duration(500)
      .delay(800 + i * 220).attr("opacity", 1));
    call.transition().duration(600).delay(1500).attr("opacity", 1);
  };
}

/* ---------------- Scene 4 — signals: the Johnsonville timeline -------- */
function sceneSignals(g) {
  const tx = 84;
  g.append("line").attr("x1", tx).attr("x2", tx).attr("y1", 84).attr("y2", 452)
    .attr("stroke", C.line).attr("stroke-width", 2);
  const nodes = [
    {y: 96, date: "2019", lines: ["TVA's CT Modernization Study recommends retiring",
      "Johnsonville units 1–16 and replacing them."]},
    {y: 228, date: "2025", lines: ["Six of the 16 legacy units are retired.",
      "Replacement aeroderivative packages are installed on site."]},
    {y: 360, date: "7 Nov 2025", lines: ["TVA decides to keep units 1–10 in continued",
      "operation — final environmental assessment and FONSI."]},
  ];
  nodes.forEach((n, i) => {
    const ng = g.append("g").attr("opacity", 0);
    ng.append("circle").attr("cx", tx).attr("cy", n.y + 8).attr("r", 7)
      .attr("fill", i === 2 ? C.green : C.vivid);
    ng.append("text").attr("x", tx + 30).attr("y", n.y + 14).attr("font-size", 18)
      .attr("font-weight", 650).attr("fill", C.paper).text(n.date);
    n.lines.forEach((line, j) => {
      ng.append("text").attr("x", tx + 30).attr("y", n.y + 42 + j * 23)
        .attr("font-size", 15.5).attr("fill", C.muted).text(line);
    });
    n._g = ng;
  });
  const jx = 716, jy = 96, sq = 62, gap = 14;
  const jg = g.append("g");
  jg.append("text").attr("x", jx).attr("y", jy - 22).attr("font-size", 17)
    .attr("font-weight", 600).attr("fill", C.paper)
    .text("Johnsonville — the 16 legacy units");
  const squares = [];
  for (let i = 0; i < 16; i++) {
    const kept = i < 10;
    const s = jg.append("g").attr("opacity", 0);
    s.append("rect").attr("x", jx + (i % 4) * (sq + gap))
      .attr("y", jy + Math.floor(i / 4) * (sq + gap))
      .attr("width", sq).attr("height", sq).attr("rx", 9)
      .attr("fill", kept ? C.green : C.deep)
      .attr("opacity", kept ? 0.88 : 1);
    s.append("text").attr("x", jx + (i % 4) * (sq + gap) + sq/2)
      .attr("y", jy + Math.floor(i / 4) * (sq + gap) + sq/2 + 5)
      .attr("text-anchor", "middle").attr("font-size", 13).attr("fill", "#fff")
      .text(i + 1);
    squares.push(s);
  }
  const ly = jy + 4 * (sq + gap) + 26;
  const leg = jg.append("g").attr("opacity", 0);
  leg.append("rect").attr("x", jx).attr("y", ly - 13).attr("width", 14)
    .attr("height", 14).attr("rx", 3).attr("fill", C.deep);
  leg.append("text").attr("x", jx + 22).attr("y", ly).attr("font-size", 14.5)
    .attr("fill", C.muted).text("6 retired in 2025");
  leg.append("rect").attr("x", jx + 168).attr("y", ly - 13).attr("width", 14)
    .attr("height", 14).attr("rx", 3).attr("fill", C.green).attr("opacity", 0.88);
  leg.append("text").attr("x", jx + 190).attr("y", ly).attr("font-size", 14.5)
    .attr("fill", C.muted).text("10 kept in operation");
  const stat = g.append("text").attr("x", 40).attr("y", 528).attr("font-size", 17)
    .attr("fill", C.paper).attr("opacity", 0)
    .text(fmt(D.signal_units) + " units at " + D.signal_plants
      + " plants sit under a recorded forward signal — " + fmt(D.signal_mw) + " MW.");
  return () => {
    nodes.forEach((n, i) => n._g.transition().duration(550)
      .delay(i * 420).attr("opacity", 1));
    squares.forEach((s, i) => s.transition().duration(400)
      .delay(500 + i * 55).attr("opacity", 1));
    leg.transition().duration(500).delay(1500).attr("opacity", 1);
    stat.transition().duration(500).delay(1700).attr("opacity", 1);
  };
}

/* ---------------- Scene 5 — the 2027–2029 pipeline (SCENARIO) --------- */
function scenePipeline(g) {
  const base = 452, top = 118;
  const ys = d3.scaleLinear().domain([0, 200]).range([base, top]);
  const chip = g.append("g");
  chip.append("rect").attr("x", 40).attr("y", 26).attr("width", 148).attr("height", 34)
    .attr("rx", 17).attr("fill", "none").attr("stroke", C.vivid).attr("stroke-width", 1.5);
  chip.append("text").attr("x", 114).attr("y", 49).attr("text-anchor", "middle")
    .attr("font-size", 14).attr("letter-spacing", "0.24em").attr("fill", C.lilac)
    .text("SCENARIO");
  const t = D.scenario.total;
  g.append("text").attr("x", 208).attr("y", 50).attr("font-size", 19).attr("fill", C.paper)
    .text("Window total: " + t.units + " units · " + fmt(t.mw) + " MW · US$ "
      + t.mid.toFixed(0) + "M base · range US$ " + t.lo.toFixed(0) + "–"
      + t.hi.toFixed(0) + "M");
  g.append("line").attr("x1", 40).attr("x2", 1120).attr("y1", base).attr("y2", base)
    .attr("stroke", C.line).attr("stroke-width", 1.5);
  const cols = [250, 580, 910];
  D.scenario.years.forEach((yr, i) => {
    const cx = cols[i], bw = 148;
    const cg = g.append("g");
    const bar = cg.append("rect").attr("x", cx - bw/2).attr("y", base)
      .attr("width", bw).attr("height", 0).attr("rx", 6).attr("fill", C.petrol);
    const whisk = cg.append("g").attr("opacity", 0);
    whisk.append("line").attr("x1", cx).attr("x2", cx)
      .attr("y1", ys(yr.hi)).attr("y2", ys(yr.lo)).attr("stroke", C.lilac)
      .attr("stroke-width", 2);
    [yr.hi, yr.lo].forEach(v => whisk.append("line")
      .attr("x1", cx - 16).attr("x2", cx + 16)
      .attr("y1", ys(v)).attr("y2", ys(v)).attr("stroke", C.lilac).attr("stroke-width", 2));
    whisk.append("circle").attr("cx", cx).attr("cy", ys(yr.mid)).attr("r", 5)
      .attr("fill", C.paper);
    const val = cg.append("text").attr("x", cx).attr("y", ys(yr.hi) - 18)
      .attr("text-anchor", "middle").attr("font-size", 26).attr("font-weight", 650)
      .attr("fill", C.paper).attr("opacity", 0)
      .text("US$ " + yr.mid.toFixed(0) + "M");
    cg.append("text").attr("x", cx).attr("y", ys(yr.hi) - 46)
      .attr("text-anchor", "middle").attr("font-size", 13).attr("fill", C.faint)
      .attr("opacity", 0).attr("class", "rng")
      .text("range " + yr.lo.toFixed(0) + "–" + yr.hi.toFixed(0));
    cg.append("text").attr("x", cx).attr("y", base + 34).attr("text-anchor", "middle")
      .attr("font-size", 21).attr("font-weight", 650).attr("fill", C.paper).text(yr.y);
    cg.append("text").attr("x", cx).attr("y", base + 60).attr("text-anchor", "middle")
      .attr("font-size", 15).attr("fill", C.muted)
      .text(yr.units + " units · " + fmt(yr.mw) + " MW");
    cg.append("text").attr("x", cx).attr("y", base + 82).attr("text-anchor", "middle")
      .attr("font-size", 13.5).attr("fill", C.faint)
      .text(yr.hgpi + " hot-gas-path · " + yr.major + " major overhaul");
    yr._bar = bar; yr._whisk = whisk; yr._val = val; yr._cg = cg;
  });
  return () => {
    D.scenario.years.forEach((yr, i) => {
      yr._bar.transition().duration(900).ease(ease).delay(i * 220)
        .attr("y", ys(yr.mid)).attr("height", base - ys(yr.mid));
      yr._whisk.transition().duration(500).delay(i * 220 + 700).attr("opacity", 1);
      yr._val.transition().duration(400).delay(i * 220 + 800).attr("opacity", 1);
      yr._cg.select(".rng").transition().duration(400)
        .delay(i * 220 + 800).attr("opacity", 1);
    });
  };
}

/* ---------------- Scene 6 — the governed base -------------------------- */
function sceneBase(g) {
  const stats = [
    {v: D.units, label: "units in the governed base", txt: true},
    {v: D.h24, label: "at or past 24,000 estimated hours", txt: true},
    {v: D.signal_units, label: "units under a forward signal", txt: true},
    {v: D.scenario.total.units, label: "crossing a mark in 2027–2029 (scenario)", txt: true},
  ];
  const sg = g.append("g");
  stats.forEach((s, i) => {
    const cx = 170 + i * 276;
    const num = sg.append("text").attr("x", cx).attr("y", 218)
      .attr("text-anchor", "middle").attr("font-size", 66).attr("font-weight", 650)
      .attr("fill", i === 1 ? C.petrol : C.paper).text("0");
    const words = s.label.split(" ");
    const lines = [words.slice(0, 3).join(" "), words.slice(3).join(" ")].filter(Boolean);
    lines.forEach((line, j) => {
      sg.append("text").attr("x", cx).attr("y", 254 + j * 22)
        .attr("text-anchor", "middle").attr("font-size", 15).attr("fill", C.muted)
        .text(line);
    });
    s._num = num;
  });
  const close = g.append("g").attr("opacity", 0);
  close.append("line").attr("x1", 240).attr("x2", 920).attr("y1", 348).attr("y2", 348)
    .attr("stroke", C.line);
  close.append("text").attr("x", 580).attr("y", 404).attr("text-anchor", "middle")
    .attr("font-size", 23).attr("fill", C.paper)
    .text("A governed base, rebuilt from public records, that a service");
  close.append("text").attr("x", 580).attr("y", 436).attr("text-anchor", "middle")
    .attr("font-size", 23).attr("fill", C.paper)
    .text("pipeline can be run against.");
  close.append("text").attr("x", 580).attr("y", 486).attr("text-anchor", "middle")
    .attr("font-size", 13.5).attr("fill", C.faint)
    .text("Distributed Fleet Radar · EIA-860 and EIA-923, 2024 · method and limits declared in the project record");
  return () => {
    stats.forEach((s, i) => countUp(s._num, s.v, 1000 + i * 120, fmt));
    close.transition().duration(700).delay(900).attr("opacity", 1);
  };
}

/* ---------------- Scene machinery ------------------------------------- */
const SCENES = [
  {key: "fleet", title: "The fleet", build: sceneMap,
   kicker: "Scene 1 of 6 — The fleet",
   headline: "1,912 gas turbines run in the United States in the 4 to 100 MW range.",
   caption: "Operating units at 775 plants, 97.0 GW of nameplate capacity, held by 512 operator groups. Every figure comes from the EIA-860 registry for 2024."},
  {key: "crossing", title: "Age vs hours", build: sceneWaterfall,
   kicker: "Scene 2 of 6 — Age vs hours",
   headline: "Age says 1,353 units are due. Hours say 790.",
   caption: "Crossing the age reading with 2024 generation (EIA-923): 784 old units run too little to be at the first mark; 221 young units run enough to be past it. 569 units are in both readings, 338 in neither."},
  {key: "marks", title: "Two marks", build: sceneMarks,
   kicker: "Scene 3 of 6 — Two marks",
   headline: "Maintenance follows two marks, not one line: 24,000 and 48,000 equivalent hours.",
   caption: "24,000 equivalent hours is the hot-gas-path mark; 48,000 is the major-overhaul mark. The fleet splits into three groups against them, and the split is what a service plan is built on."},
  {key: "signals", title: "Signals", build: sceneSignals,
   kicker: "Scene 4 of 6 — Signals",
   headline: "The ranking is not the decision. Johnsonville was closed — then reopened.",
   caption: "Johnsonville ranked first on the simple reading. A recorded signal is a dated, sourced fact about the future; it overrides the ranking, and it can change."},
  {key: "pipeline", title: "Pipeline", build: scenePipeline,
   kicker: "Scene 5 of 6 — Forward pipeline",
   headline: "98 units cross a maintenance mark in 2027–2029.",
   caption: "Scenario, not a record: crossings projected at each unit's 2024 run rate and priced with published $/kW references by machine class. Announced retirements are removed. The range is the honest form of the number."},
  {key: "base", title: "The base", build: sceneBase,
   kicker: "Scene 6 of 6 — The base",
   headline: "Every figure in this demo traces to a public record.",
   caption: "No telemetry, and no estimate presented as a measurement. Where the record ends — starts, service holders, unit-level generation — the demo says so instead of filling the gap."},
];

const groups = SCENES.map(s => {
  const g = svg.append("g").attr("opacity", 0).style("pointer-events", "none");
  s._animate = s.build(g);
  return g;
});
const listEl = d3.select("#scenelist");
SCENES.forEach((s, i) => {
  listEl.append("button").text((i + 1) + " · " + s.title)
    .on("click", () => { stopAuto(); go(i); });
});
const prog = d3.select("#progress");
SCENES.forEach(() => prog.append("i"));
let idx = -1, seq = 0, playing = false, autoTimer = null;

function setText(s) {
  ["kicker", "headline", "caption"].forEach(id => {
    const el = document.getElementById(id);
    el.style.opacity = 0;
    setTimeout(() => { el.textContent = s[id]; el.style.opacity = 1; }, 240);
  });
}
function go(i) {
  if (i === idx) return;
  const my = ++seq;
  const prev = idx; idx = i;
  const s = SCENES[i];
  setText(s);
  if (prev >= 0) groups[prev].transition().duration(420).attr("opacity", 0)
    .style("pointer-events", "none");
  groups[i].transition().duration(420).attr("opacity", 1)
    .style("pointer-events", "auto");
  setTimeout(() => { if (my === seq) s._animate(); }, 460);
  listEl.selectAll("button").classed("on", (d, j) => j === i);
  prog.selectAll("i").classed("on", (d, j) => j <= i);
  document.getElementById("prev").disabled = i === 0;
  document.getElementById("next").disabled = i === SCENES.length - 1;
}
function stopAuto() {
  playing = false; clearTimeout(autoTimer);
  document.getElementById("play").textContent = "Play";
}
function schedule() {
  clearTimeout(autoTimer);
  if (!playing) return;
  autoTimer = setTimeout(() => {
    if (idx < SCENES.length - 1) { go(idx + 1); schedule(); }
    else stopAuto();
  }, 9000);
}
document.getElementById("prev").addEventListener("click", () => { stopAuto(); go(idx - 1); });
document.getElementById("next").addEventListener("click", () => { stopAuto(); go(idx + 1); });
document.getElementById("play").addEventListener("click", function() {
  if (playing) { stopAuto(); return; }
  playing = true; this.textContent = "Pause";
  if (idx === SCENES.length - 1) go(0);
  schedule();
});
document.addEventListener("keydown", e => {
  if (e.key === "ArrowRight" && idx < SCENES.length - 1) { stopAuto(); go(idx + 1); }
  if (e.key === "ArrowLeft" && idx > 0) { stopAuto(); go(idx - 1); }
});
window.__demo = {go: i => { stopAuto(); go(i); }, count: SCENES.length};
const startAt = parseInt((location.hash.match(/scene=(\d+)/) || [])[1], 10);
go(Number.isInteger(startAt) && startAt >= 1 && startAt <= SCENES.length
   ? startAt - 1 : 0);
"""

def main() -> None:
    data = build_data()
    d3_src = D3_FILE.read_text().replace("</script", "<\\/script")
    app = APP_JS.replace("__DATA__", json.dumps(data))
    html = (HTML_HEAD
            .replace("/*__D3__*/", d3_src)
            .replace("/*__APP__*/", app))
    OUT.write_text(html)
    print(f"demo v2 generated: {OUT} ({len(html)/1024:.0f} KB, "
          f"{data['units']} units, self-contained)")


if __name__ == "__main__":
    main()
