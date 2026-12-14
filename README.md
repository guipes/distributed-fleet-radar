# Distributed Fleet Radar

A governed database of the North American distributed gas turbine fleet,
built entirely from public sources (EIA Form 860 and EIA Form 923, 2024),
with a service-window method, a manufacturer attribution layer, a forward
signals layer, an interactive panel, plant and group briefs, and a
guardrailed question-answering agent over the same governed views.

Every field carries its source. Every estimate is labelled as an estimate,
with its assumption written down. Absences are recorded as absences
("not attributed", "not public"), never filled in.

**Live panel:** [wakecountyradar.com](https://wakecountyradar.com) opens
with a six-scene guided demo, then the full Radar: key figures, map,
age versus hours, manufacturers, forward signals, the 2027-2029
pipeline scenario, questions and answers, and method with limits.

## The fleet in numbers

- **1,912 units** in **775 plants**, **97.0 GW** of nameplate capacity:
  operating (status OP), natural gas as primary fuel, GT or CT prime
  movers, 4 to 100 MW per generator (the "Distributed" cut; see
  `docs/distributed-scope.md`).
- **547 legal entities** consolidated into **512 operator groups**.
- Reading by age alone would put 1,353 units in the service decision zone.
  Reading by estimated operating hours moves the map: **569 units are in
  both readings, 784 leave, 221 enter** (see the method below).

## The method in brief

Estimated accumulated equivalent operating hours (EOH) per unit:

    EOH = capacity factor 2024 x 8,760 h x unit age

The capacity factor is computed at plant x prime mover level: net
generation 2024 from EIA-923 (Page 1) divided by the summer capacity of
the plant's natural-gas GT/CT generators from EIA-860. The result is
read against the two public maintenance milestones for this class of
machine:

- **Hot gas path tier: 790 units, 38.1 GW** at or past **24,000**
  estimated EOH.
- **Major overhaul tier: 533 units, 23.6 GW** at or past **48,000**
  estimated EOH.

An earlier single cut at 32,000 EOH (695 units) was retired on
2026-12-14: 32,000 is not a maintenance milestone. Full method,
including the score weights, in `docs/service-window.md`.

### Declared limits

- **Capacity factor cap.** The raw plant ratio exceeds 100% for some
  cogeneration plants. The published factor is capped at 1.0 and those
  units are flagged (`cf_capped`); for them the estimated EOH is a
  **ceiling** (age x 8,760), not a point estimate. 42 units in the
  milestone tiers are capped.
- **Starts are not in the public data.** EIA publishes no start counts,
  and starts drive wear on peaking units. The hours-only reading is a
  floor for the 781 flagged peaker-profile units; a separate
  starts-weighted scenario exists and is never summed into the base case.
- **Generation is plant-level, not unit-level.** EIA-923 Page 4
  (per-generator generation) matched only 15% of units and was
  discarded; the plant x prime mover factor is applied to the plant's
  units.
- **2024 is held constant.** The projection assumes the 2024 run rate
  represents each unit's life; for older units this tends to be
  conservative.
- **Attribution is partial by design.** Manufacturer and current service
  holder are recorded only where a public source states them, per plant,
  with the source cited. In the milestone tiers, 40.0% of MW
  (24,000 EOH tier) and 32.7% of MW (48,000 EOH tier) carry a sourced
  manufacturer attribution; the rest is recorded as not attributed.

## Signals layer

Public decisions about the future (retirements, replacements, life
extensions, expansions) are recorded with source and date in
`data/processed/forward_signals.csv`, and they can reclassify a unit
that the hours reading ranks at the top. Worked example: Johnsonville
(TVA), the number 1 plant by the simple reading, had its legacy-unit
retirement decided in a 2019 TVA study; on 7 November 2025 TVA decided
to keep 10 of the 16 units in continued operation, and the plant is now
classified as partially open. Signals carry dates because decisions
change.

## The dollar scenario

`output/fase2/dollar-scenario-2026-12-14.md` values the maintenance
events (hot gas path inspections and major overhauls) that units are
projected to reach, year by year, from each unit's own hours
trajectory. For 2027-2029: **98 units, 4,868 MW, US$ 134.1M / 230.0M /
351.4M (low / base / high)**. Unit costs in $/kW are separated by
machine class, each with its public source printed next to it;
announced retirements are removed before the sum; the peaker
starts-weighted case runs as a separate scenario.

**This is a scenario, not data.** It measures projected milestone
crossings, not total fleet maintenance spend: the 533 units already
past 48,000 EOH generate no events in it by construction.

## How to run

Download the 2024 source files from EIA and place them under
`data/raw/` (the raw files are not in this repository):

- EIA-860 (file `eia8602024.zip`): https://www.eia.gov/electricity/data/eia860/
- EIA-923 (file `f923_2024.zip`): https://www.eia.gov/electricity/data/eia923/

Then:

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt

.venv/bin/python src/ingest_eia860.py     # governed base (DuckDB + CSVs)
.venv/bin/python src/enrich.py            # hours estimate, tiers, flags
.venv/bin/python src/attribute.py         # manufacturer attribution
.venv/bin/python src/signals.py           # forward signals
.venv/bin/python src/scoring.py           # priority scoring
.venv/bin/streamlit run src/panel.py      # interactive panel
.venv/bin/python src/briefs.py            # plant and group briefs
.venv/bin/python src/build_demo_v2.py     # animated demo (output/fase3/)
.venv/bin/python src/build_onepager.py    # executive one-pager (PDF)
.venv/bin/python src/build_cenario_dolar.py  # dollar scenario
.venv/bin/python src/evals.py --check-gold   # gold set against the base
.venv/bin/python src/agent.py --self-test    # agent guardrails, no LLM key
.venv/bin/python src/agent.py "How many units are at or past 48,000 EOH?"
        # live questions need ANTHROPIC_API_KEY or OPENAI_API_KEY in the
        # environment; the agent prototype has never run live in production
.venv/bin/python src/mcp_server.py        # MCP server (stdio)
```

The panel, briefs, agent, evals and demo all read the same views
(`src/db.py`) over the published CSVs in `data/processed/`. If two
products disagree, that is a bug, not an interpretation.

## Repository structure

- `src/` — ingestion, enrichment, attribution, signals, scoring, the
  access layer (`db.py`), Streamlit panel, LangGraph agent, MCP server,
  evals, briefs, demo and one-pager builders, scenario builders, and the
  vendored D3 library used by the demo.
- `data/processed/` — the governed base as published CSVs (units,
  operators, attribution, service holders, forward signals). The DuckDB
  file is a build product and is rebuilt from these CSVs.
- `docs/` — the service-window method, the data dictionary, and the
  fleet-cut criterion.
- `quality/` — the project's data quality controls (C-01 to C-13) and
  the generated quality report.
- `evals/` — a gold set of questions verifiable against the base.
- `output/` — phase 2 and 3 products: enriched CSVs, method notes, the
  dollar scenario document and its per-unit projection, briefs, the
  animated demo, and the generic executive one-pager.
- `scrolly/` — the scrollytelling page and its data extracts.

## Data sources

- EIA Form 860 (2024), generator, plant, owner and environment files:
  https://www.eia.gov/electricity/data/eia860/
- EIA Form 923 (2024), Page 1 generation and fuel data:
  https://www.eia.gov/electricity/data/eia923/
- Manufacturer attribution and service-holder sources are cited per
  plant inside `data/processed/plant_attribution.csv` and
  `data/processed/service_holders.csv`.
- Forward-signal sources are cited per signal in
  `data/processed/forward_signals.csv`.

## License

TODO: the repository owner has not yet chosen a license for this
project. Until one is added, treat the code and documents as
all-rights-reserved by the owner. The underlying fleet data derives
from U.S. EIA public releases.
