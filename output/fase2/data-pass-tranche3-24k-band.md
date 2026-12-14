# Single data pass — attribution tranche 3 (hot gas path tier)

Round of 14 Dec 2026, motivated by the change of the published reading: the
single 32,000 EOH cut was retired and the hours reading became two
tiers (hot gas path ≥ 24,000 EOH; major overhaul ≥ 48,000 EOH).
The 24k tier brings in 95 units (5,944 MW, 41 plants) that were never
in the H2/H3 hot set and had never been researched.
This round researched those 41 plants, plant by plant, in the same
standard as tranches 1 and 2: a public source naming manufacturer or model,
checked against the units' count, capacity and year; without a source, the
record is "researched, not attributed", never a guess.

## Result of the round

- **34 plants attributed, 6 researched and not attributed** (plus
  Greenwood units 3-4, which enter through the tranche 2 attribution: the
  Missouri DNR license lists the plant's four units as GE
  MS7001B, and the tranche 2 note already recorded that the attribution holds
  for any subset).
- **85 of the 95 units attributed (5,596 MW); 10 remain not attributed
  (348 MW)**: Sarpy County (2), McCartney (2), Chester Operations (2),
  Berry Placerita (2), Bountiful City (1) and Brush Generation Facility
  (1), each with the reason in the reference table.
- New Siemens fleet in the tier: Paddys Run (LG&E) is a Westinghouse
  W-301G of 1968 (Kentucky Title V license) and Redding Power is a
  Siemens SGT-800 of 2011 (official document of the City of Redding):
  +2 units, +75 MW.
- Two new manufacturers enter the base: Solar Turbines (MMSD Jones
  Island, Algonquin Windsor Locks, NCSU CCUP) and Pratt & Whitney
  (Klamath Expansion, FT8 TwinPac; Tinker, FT4A-9DE of 1971).
- Woodsdale (Duke, OH) is ABB GT11N, the second ABB/Alstom case in the base
  after Midland.

## Traps recorded (and avoided)

- **McCartney (Springfield, MO)**: all sources with an OEM (GE
  LM6000VELOX/LM6000 PC SPRINT) are from the new units CT3-CT5, of
  2027; the 2002 units in scope stayed without attribution.
- **Brush**: the testimonies citing Siemens-Westinghouse 251AA cover
  Brush 1, 3 and 4; the GT3 in scope is from the Brush II block, without a source.
- **Worthington**: the IURC release cites in the same text a
  neighboring plant in Lawrence County with GE 7EA; Worthington is GE LM6000.
- **Power Island (INEOS Chocolate Bayou)**: GEN1, of 1985, was
  explicitly excluded; the TCEQ LM6000s are GEN2/GEN3, of 2020.
- **Algonquin Windsor Locks**: the same Title V that attributes GTG2
  (Solar Titan 130, 2012) names the plant's old unit as GE
  MS6001(B); the two were not mixed.
- **Chester Operations**: the only Siemens mention says the project
  "considered" a Siemens turbine before construction; it is not
  evidence of the installed equipment.

## Scope and the Millcreek MC1 extension

The tranche 3 attribution holds for the researched units of the 24-32k
band and **does not** extend to the hot units of the same plant:
Yucca GT1-GT3 (1971-73), Tracy generator 4, Redding unit 5, Power Island
GEN1, Windsor Locks GTG and MMSD GEN1 were kept out,
even when the plant was attributed (guard recorded in
`src/attribute.py`). The only admitted extension is Millcreek MC1: the
same Utah DAQ document that attributes MC2 names the plant's two turbines,
MC-1 and MC-2, as GE LM6000, with identical capacity
(40 MW). With that, the hot-units file gains exactly one
new attributed unit (126 units, 9,663 MW).

Documented leads for a future round, without attribution in this round:
Windsor Locks GTG named GE MS6001(B) in the Title V; Redding unit 5
cited as SGT-800 in the city document, with a divergent year in the base
(2002 against the 2011 installation of unit 6).

## The two tiers after the round (nameplate MW)

**Major overhaul (≥ 48,000 EOH): 533 units, 23,594 MW.**
Attributed coverage: 98 units, 7,705 MW (32.7%), all from the existing
research (this tier is a subset of the researched hot set).

| Manufacturer | Units | MW | % of the tier |
| --- | ---: | ---: | ---: |
| GE Vernova | 78 | 5,950 | 25.2% |
| ABB (Alstom legacy) | 12 | 1,045 | 4.4% |
| Siemens Energy (Westinghouse) | 8 | 710 | 3.0% |
| Not attributed | 435 | 15,889 | 67.3% |

**Hot gas path (≥ 24,000 EOH): 790 units, 38,143 MW.**
Attributed coverage: 211 units, 15,259 MW (40.0%).

| Manufacturer | Units | MW | % of the tier |
| --- | ---: | ---: | ---: |
| GE Vernova | 175 | 12,727 | 33.4% |
| ABB (Alstom legacy) | 17 | 1,522 | 4.0% |
| Siemens Energy (Westinghouse) | 9 | 743 | 1.9% |
| Pratt & Whitney | 6 | 200 | 0.5% |
| Siemens Energy | 1 | 42 | 0.1% |
| Solar Turbines | 3 | 25 | 0.1% |
| Not attributed | 579 | 22,884 | 60.0% |

## Files

- `src/attribute.py` (ATTRIBUTIONS_T3 / NOT_ATTRIBUTED_T3 + scope guard)
- `data/processed/plant_attribution.csv` (70 rows: 14 + 16 + 40)
- `output/fase2/unidades-atribuidas.csv` (regenerated; +1 unit: Millcreek MC1)
- `output/fase2/unidades-banda-24k.csv` (new: the 95 units of the band with attribution applied)
- Panel published: manufacturer table rebased on the two tiers.
