# SCENARIO — Dollar value of the maintenance events 2025-2027

> **This is a SCENARIO, not data.** No dollar number in this document was
> measured on the fleet: each value is the product of a crossing projection
> (estimate upon estimate) by a public reference unit cost
> ($/kW), presented in a low/base/high range with the source of each $/kW
> printed next to it. It serves to size the order of magnitude and prioritize
> commercial conversation. It does not serve as a forecast, a budget or a fact about
> any individual unit.
>
> Built on 14 December 2026, by the method defined by Guilherme.
> Code: `src/build_cenario_dolar.py`. Unit-by-unit projection:
> `output/fase2/cenario-dolar-projecao.csv` (every aggregate in this document
> can be re-derived from it). Unit base:
> `output/fase2/unidades-enriquecidas.csv` (regenerated on 14 Dec 2026, with
> `cf_capped` and `peaker_flag`).

## 1. The method (the defined structure)

It is not a generic value per MW of fleet. It is the value of the **events** that each
unit should trigger within a defined horizon:

1. **Event.** Two milestones, the ones adopted in the method correction of 14 Dec 2026:
   hot gas path inspection (HGPI) at **24,000 estimated EOH** and
   major overhaul at **48,000 estimated EOH**. Each event has
   a cost in **$/kW of nameplate**.
2. **When.** With each unit's estimated EOH (with the capacity factor
   cap applied) and its 2024 hours/year held constant,
   the year in which it crosses each milestone is projected. Horizon: the **3 years
   following the data year — 2025, 2026 and 2027**.
3. **Counting rule.** A unit that has already passed one milestone but has not reached the
   next counts only for the **next** event. A unit that crosses both
   milestones within the window counts **both** events. A unit already beyond
   48,000 EOH generates no event in this method (see Limits, item L2).
4. **Cost per event.** Separated by machine type and size, because
   aeroderivative and heavy frame cost very differently per kW (section 2).
5. **The sum.** For each year: the sum, over the units crossing in that year,
   of nameplate MW × $/kW of the event, by event type and class.
6. **Adjustments.** Announced retirements are removed (section 5). Peakers run in a
   **separate scenario**, with a weight for starts (section 4), and are never
   mixed into the base case.
7. **Presentation.** Low/base/high ranges, source of each $/kW next to it, everything
   labelled as a scenario.

**MW base:** nameplate capacity (`nameplate_mw`), the same as the project's zone
totals (790 units / 38,143 MW in the 24k tier; 533 / 23,594 MW
in the 48k one).

**Classification of the units.** Two routes, with declared coverage:

- **By model** (manufacturer/model attribution of phase 3, with a public source
  per plant): class read from the model — aeroderivative (LM, FT8, RB211…),
  heavy frame (7E/7EA, MS7001, W501, GT11…), light industrial (SGT, Solar…).
- **By size** (no model attribution): nameplate bands <25 MW,
  25-50 MW, 50-75 MW, ≥75 MW, each priced by the $/kW of the class
  indicated as a **declared proxy** (table in section 2).

Coverage: in the whole fleet, 125 of 1,912 units (6.5%) have an attributed
model. **Among the 133 units that cross milestones in the base-case window,
only 2 have an attributed model** (the two Frame 7B/E of T.H. Wharton); the other
131 are classified by size. Phase 3 attribution covered the units already
in the hot zone (H2/H3), and almost all of them have already passed the milestones — that is why
whoever crosses now is, almost always, a unit without an attributed model. This is the
dominant structural limit of the scenario (L1).

## 2. Cost assumptions: each $/kW with its source

Manufacturers do not publish an inspection price table; the academic
literature on the theme explicitly records that "there is not much public
information" about these costs (Rodilla et al., IIT Comillas, 2012). What
exists publicly are absolute costs per event, per machine class,
in technical guides, industry press and one regulatory proceeding. Each $/kW
below is derived from a published absolute cost, divided by a
**declared reference capacity** of the class:

| Class | Event | Low | Base | High | Derivation (published absolute cost ÷ reference capacity) |
|---|---|---|---|---|---|
| Heavy frame | HGPI | 9 | 10 | 13 | EPRI: an HGPI of a 7EA costs US$ 750k to US$ 1M, plus US$ 100-150k of technical supervision → ÷ 85 MW (nominal nameplate of the 7EA) = 8.8 to 11.8; the high (13) includes the supervision |
| Heavy frame | Major overhaul | 22 | 33 | 44 | **Declared F→E proxy:** Oxmaint guide: major overhaul of a 7FA class costs US$ 4-8M (parts and labor) → ÷ 180 MW (170-190 MW range of the 7FA) = 22 to 44; base = midpoint US$ 6M. No public absolute cost of a class E major overhaul was found; the $/kW of the neighboring larger F class is used |
| Aeroderivative | HGPI | 20 | 40 | 60 | Turbine Trader (used-market guide): aeroderivative HGPI ~US$ 1-3M per engine → ÷ 50 MW (LM6000 reference) = 20 to 60. Corroboration: Nova Scotia Power regulatory proceeding (UARB, 2010) records an actual final cost of CA$ 2.53M for one LM6000 hot section overhaul (~US$ 48/kW in 2010 dollars) |
| Aeroderivative | Major overhaul | 60 | 100 | 160 | Turbine Trader: aeroderivative major inspection ~US$ 3-8M per engine → ÷ 50 MW = 60 to 160 |
| Light industrial | HGPI | 7 | 13 | 20 | Mechvox (industrial guide 2026): hot gas path inspection US$ 100-300k → ÷ 15 MW (reference of the <25 MW band) = 7 to 20 |
| Light industrial | Major overhaul | 33 | 65 | 130 | Mechvox: major overhaul US$ 500k to US$ 2M+ → ÷ 15 MW = 33 to 130 |

**Proxies of the size bands** (units without an attributed model; the $/kW is that of
the indicated class, with no evidence that the individual unit belongs to
it):

| Size band | $/kW applied | Declared justification |
|---|---|---|
| <25 MW | Light industrial | Small industrial machines dominate the band in the scope's fleet |
| 25-50 MW | Aeroderivative | Band of the LM2500/LM6000 and of frames 5/6; the aeroderivative is adopted, the more expensive reading of the two |
| 50-75 MW | Aeroderivative | Band of the LM6000 and the SGT-800; same adoption |
| ≥75 MW | Heavy frame | In the scope's vintage fleet, ≥75 MW is territory of frame class E/B (7E/7EA, W501) |

**Sources (read in full on the cited pages):**

- EPRI Journal, "Building Utility Planned Outage Expertise" — HGPI of a 7EA
  between US$ 750 thousand and US$ 1 million; technical supervision of US$ 100-150 thousand
  (TVA fleet of 32 7EA).
  https://eprijournal.com/building-utility-planned-outage-expertise/
- Oxmaint, "Gas Turbine Major Overhaul Planning & Execution Guide" —
  a major overhaul is an event of US$ 4-12M; 7FA class, US$ 4-8M in parts
  and labor; HA classes, US$ 7-12M.
  https://mail.oxmaint.com/industries/power-plant/gas-turbine-major-overhaul-planning-execution-guide
- DMA Europa / Sulzer, "Maximizing turbine productivity" — the 7FA produces
  170-190 MW per unit (reference capacity of the conversion above);
  typical repair of the same hot gas path components ~US$ 1.5M.
  https://news.dmaeuropa.com/press-releases/maximizing-turbine-productivity/
- PSM, "How to Extend Gas Turbine Hot Gas Path Inspection Intervals" —
  HGP parts US$ 500 thousand to US$ 2M+; labor and execution US$ 200-500
  thousand; real example: HGP inspection of a 7F ≈ US$ 1.8M per unit (parts +
  labor + lost revenue) — corroborates the frame range (~US$ 10/kW).
  https://blog.psm.com/blog/how-to-extend-gas-turbine-hot-gas-path-inspection-intervals
- Turbine Trader, "Gas Turbine Buyers Guide" — three levels of aeroderivative
  maintenance: HGPI ~25,000 h, ~US$ 1-3M; major inspection ~50,000 h,
  ~US$ 3-8M.
  https://www.turbine-trader.com/gas-turbine-buyers-guide
- Nova Scotia Power, Capital Item CI 28752 (UARB proceeding, 2010) — "LM6000 —
  Overhaul Tuft's Cove #5 Engine": final cost CA$ 2,532,039 for a hot
  section overhaul with replacement of 100% of the 1st-stage HPT blades (2010
  dollars).
  https://docketwatch.ca/document/M03507-exhibits-N-1/file
- Mechvox, "Industrial Gas Turbine Maintenance and Overhauling (2026
  Guide)" — US cost table: hot gas path inspection
  US$ 100-300 thousand every 20-24 thousand hours; major overhaul US$ 500 thousand to
  US$ 2M+ every 48-100 thousand hours.
  https://mechvox.com/industrial-gas-turbine-maintenance-and-overhauling/
- Prismecs, maintenance guides summarizing GE Vernova's GER-3620 Rev P —
  dual limits of class B/E: HGPI at 24,000 factored hours **or 1,200
  factored starts**; major overhaul at 48,000 hours **or 2,400 starts**;
  GER-3620 reference peaker profile: 150 starts/year, 4 h/start,
  600 h/year; start factors: warm start 0.5-0.9; fast peaking start in class B/E 3.5-4.0.
  https://prismecs.com/blog/combustion-vs-hot-gas-path-vs-major-inspection
  and https://prismecs.com/blog/gas-turbine-maintenance-intervals

## 3. Base case — hours only, no starts weight

### 3.1 Crossings by year, event and class (units)

| Year | Event | <25 MW | 25-50 MW | 50-75 MW | ≥75 MW | Frame (model) | Total |
|---|---|---|---|---|---|---|---|
| 2025 | HGPI (24k) | 7 | 4 | 3 | 9 | 0 | **23** |
| 2025 | Major overhaul (48k) | 9 | 8 | 5 | 0 | 2 | **24** |
| 2026 | HGPI | 9 | 0 | 4 | 0 | 0 | **13** |
| 2026 | Major overhaul | 8 | 5 | 4 | 11 | 0 | **28** |
| 2027 | HGPI | 1 | 6 | 21 | 2 | 0 | **30** |
| 2027 | Major overhaul | 1 | 4 | 4 | 6 | 0 | **15** |
| **Window** | **Total** | **35** | **27** | **41** | **28** | **2** | **133** |

That is 133 events in 133 units (no unit crosses both milestones
within the window at the hours-only pace). By event in the window: 66 HGPI
(3,264 MW of nameplate) and 67 major overhauls (3,219 MW).

### 3.2 Value by year — base case (US$ millions)

| Year | Events | MW (nameplate) | Low | Base | High |
|---|---|---|---|---|---|
| 2025 | 47 | 2,049 | 58.6 | 96.6 | 152.7 |
| 2026 | 41 | 1,822 | 55.2 | 91.1 | 138.4 |
| 2027 | 45 | 2,612 | 66.9 | 119.0 | 179.5 |
| **Window (3 years)** | **133** | **6,483** | **180.7** | **306.7** | **470.6** |

By event in the window (base column): HGPI US$ 95.8M; major overhaul
US$ 210.9M. By class in the window (base column): 50-75 MW band
US$ 144.2M (41 events); 25-50 MW band US$ 86.3M (27); ≥75 MW band
US$ 57.3M (28); <25 MW band US$ 15.1M (35); frame by model
US$ 3.7M (2). That is: **the base case is dominated by the two size bands
priced by the aeroderivative proxy** (US$ 230.5M of the US$ 306.7M of the
base column) — see L1.

Units with the peaker flag participate in the base case at their hours-only
pace: 42 of the 133 events are theirs. What starts would do to them is the
scenario of section 4, kept separate.

## 4. Peaker scenario — starts weight, separate from the base case

**Population:** the 781 units with `peaker_flag` (decision zone by age,
below the 24k EOH tier; median of 175 hours/year). For them, the
hours-only criterion understates wear, because manufacturers count
starts in equivalent hours — and EIA does not publish starts. The scenario
runs **only this population**, with an annual EOH rate = the unit's hours/year +
starts/year × EOH per start. The accumulated EOH from starts is **not**
rewritten: the starts weight accelerates the forward projection, not the
past (conservative reading of the stock, declared).

**Start assumptions (declared, with source):**

| Assumption | Low | Base | High | Source / derivation |
|---|---|---|---|
| EOH per start | 10 | 20 | 40 | Base 20 = equivalence of GE's own dual limits for class B/E (24,000 h ÷ 1,200 starts; 48,000 ÷ 2,400). Low 10 = factor 0.5 (regime dominated by warm starts, factor 0.5-0.9 in GER-3620). High 40 = factor 2.0 (mix with fast peaking starts; below the 3.5-4.0 factor of the pure fast start in class B/E) |
| Starts/year | 75 | 150 | 300 | Base 150 = GER-3620 reference peaker profile (150 starts/year, 600 h/year). Low = half the profile. High = heavy cycling (GE materials work cases of 300-400 starts/year) |
| Additional EOH/year | +750 | +3,000 | +12,000 | Product of the set's two factors |

The three sets are **coherent** (low with low, base with base, high
with high): the peaker scenario range combines the starts uncertainty with the
$/kW uncertainty of the same column.

### Result of the peaker scenario (only the 781 flagged units)

| Set | Events in the window | MW (nameplate) | Low (US$ M) | Base (US$ M) | High (US$ M) |
|---|---|---|---|---|---|
| Low (75 starts × 10 EOH) | 63 HGPI | 3,488 | 51.5 | 91.6 | 134.7 |
| Base (150 starts × 20 EOH) | 167 HGPI | 10,268 | 150.1 | 262.3 | 384.2 |
| High (300 starts × 40 EOH) | 742 HGPI + 188 major overhaul | 50,110 | 1,021.6 | 1,731.5 | 2,609.1 |

**Headline reading (coherent sets):** low **US$ 51.5M**, base
**US$ 262.3M**, high **US$ 2,609.1M** in the 3-year window — against
only 42 events that these same units generate in the hours-only base case.
By year, in the base set: 2025 = 62 events, US$ 90.0M; 2026 = 36
events, US$ 53.1M; 2027 = 69 events, US$ 119.2M (base column).

The high set is an **aggressive upper bound**, not an expectation:
it supposes each of the 781 peakers cycling at the top of the GER-3620 peaking
envelope for three years in a row (+12,000 EOH/year), which takes 742 of them
to HGPI and 188 to major overhaul within the window. The distance between the
base case (42 events) and the peaker base set (167) is the measure of what the
public data does not see: starts.

## 5. Retirement adjustment — what left and what stayed

**Rule 1 (planned retirement year in EIA-860 earlier than the crossing
year):** applied event by event in both scenarios. In the base case,
it **removes 0 events** — no unit crossing in the window has a planned
retirement earlier than the crossing. In the peaker scenario, it removes 0 events in the
low and base sets and **13 events in the high set (US$ 47.1M in the
base column)**: they are peakers whose accelerated crossing would fall after the
registered retirement year.

**Rule 2 (decided retirement/replacement signals,
`data/processed/forward_signals.csv`):**

| Signal | Units | MW (nameplate) | Events in the window |
|---|---|---|---|
| Johnsonville — 6 units retired in 2025 (GT4-GT9) | 6 | 408 | 0 (their next milestone, 48k EOH, is ~15 years away at the 2024 pace) |
| Johnsonville — 10 units kept (TVA decision of 7 Nov 2025) | 10 | 680 | 0 — **they stay in the scenario**, by the reversal; they also do not cross in the window |
| Newman — PACE block (CT1/CT2, contracted replacement) | 2 | 170 | 0 (already beyond both milestones: estimated EOH of 252k) |

The other signals remove nothing in this window, for each one's recorded reason: JM Shafer (replacement only **proposed** in a disputed plan; the 5 LM6000 are already beyond both milestones), Clark (regulatory horizon 2033/34, outside the window; units already beyond the milestones), T.H. Wharton (new construction proposed, no decided retirement of the old ones — its two crossing units are **inside** the base case) and PacifiCorp (gas retirements from 2029 on, outside the window).

## 6. Unprojectable units

**49 units, 1,539 MW of nameplate**, out of all the sums: 6 without recorded hours/year
(and without estimated EOH) and 43 with **zero** hours in 2024 (capacity
factor of zero in the data year — plant with no NG generation recorded in
2024). All are below the first milestone or without an estimate; no
event is imputed to them. If part of these units returned to operation after
2024, the scenario understates them by up to 49 potential HGPI events — with no
public data to say which ones.

## 7. Limits (read before citing any number)

- **L1 — The proxy rules the result.** 131 of the 133 events of the base case are
  from units without an attributed model, priced by size band. The
  25-75 MW bands use aeroderivative $/kW, the most expensive class per kW:
  if the real composition of these bands is dominated by frames (Frame 5/6,
  SGT-800), the value falls toward the low column or below it. The
  ≥75 MW band uses the inverse (frame proxy). No band $/kW is evidence
  about the individual machine.
- **L2 — Whoever has already passed both milestones does not appear.** 533 units
  (23,594 MW) are already beyond 48,000 estimated EOH and generate **zero** events
  in this method, because the rule counts only the next milestone of a two-step
  ladder. In practice, these units live in repeated inspection cycles (the next HGPI of a
  new cycle is not counted). The scenario measures
  **milestone crossings of units that have not yet reached them**, not the
  fleet's total maintenance spend — which is larger, and by construction outside
  this design.
- **L3 — EOH is an estimate with a ceiling.** EOH comes from the 2024
  capacity factor projected over the whole life (conservative for old units) and,
  in the 43 units with `cf_capped`, it is a physical ceiling (age × 8,760), not
  a point estimate. Crossings of these units may be
  early relative to the real.
- **L4 — Constant pace.** 2024 hours/year repeated for three years: no
  dispatch trend, no gas price, no unannounced economic retirement. An atypical year in 2024 shifts crossings between the years of the
  window (the window total is more robust than the distribution by year).
- **L5 — Mixed-year prices.** The absolute costs of the sources are from
  2010 (Nova Scotia Power proceeding, in CA$) to 2026 (guides), with no monetary
  or exchange correction beyond the approximate 2010 conversion. The low/high
  ranges absorb part of that; they are not confidence intervals.
- **L6 — Cost scope.** The $/kW cover the inspection event (parts and
  services of the event, per the source). They do not include lost revenue during the
  outage, replacement energy, balance-of-plant, HRSG or generator — which
  in a real event can rival the cost of the event itself.
- **L7 — The high peaker scenario is a bound.** See section 4: +12,000
  EOH/year for all 781 units is the envelope, not the center. The peaker base
  set (150 starts × 20 EOH) is the working reading; even it
  applies a single starts profile to very different plants.
- **L8 — Nothing here is per unit.** Even the attached CSV is a projection under
  declared assumptions: it says where the scenario concentrates value, not when
  a specific turbine will stop.

## Files

- Projection by unit and event: `output/fase2/cenario-dolar-projecao.csv`
  (1,306 rows: base case, three peaker sets, removed events
  marked with `incluido = nao` and the reason).
- Aggregates: `output/fase2/cenario-dolar-resumo.json`.
- Code: `src/build_cenario_dolar.py`.
