# Single data pass — attribution tranche 2 + service holder

Round of 12 Dec 2026, over plants 16 to 30 of the priority ranking
(plus Tait, which tranche 1 had not researched), descending the ranking
plant by plant: manufacturer, service holder and signal checked in the
same pass. Public sources cited per record; without a source, the
recorded result is "not attributed" or "not located", never a guess.

## Manufacturer attribution (src/attribute.py, table plant_attribution.csv)

13 plants attributed, 3 researched and not attributed:

| Plant | Manufacturer / model | Confidence |
| --- | --- | --- |
| Tait Electric Generating Station | GE Vernova 7EA (7E.03) | high |
| West Lorain | GE Vernova 7EA | high |
| Jackson Generating Station | GE Vernova LM6000 (6) + 7EA (1) | high |
| Oyster Creek Unit VIII | GE Vernova Frame 7EA | high |
| JM Shafer Generating Station | GE Vernova LM6000-PA | high |
| Comanche (OK) | Siemens Energy (Westinghouse) W501B | high |
| Harry L. Oswald | GE Vernova LM6000 (6) + Frame 7EA (1) | high |
| Midway Sunset Cogen | GE Vernova Frame 7E | high |
| Georgetown | GE Vernova 7E.03 | high |
| Colorado Bend Energy Center | GE Vernova 7E.03 | high |
| Dean | GE Vernova 7EA | high |
| Whitehorn | GE Vernova Frame 7E (MS7001E) | high |
| Greenwood (MO) | GE Vernova MS7001B | high |

Not attributed, with the reason in the reference table: ExxonMobil Baytown
Refinery, ExxonMobil Baytown Turbine and Freeport Energy (Olin). At the two
Baytown plants there is a lead from GE frame user committees, which is not
per-unit evidence. At Freeport, the only documented 501F in the complex
belongs to Freeport Energy Center (Dow/Calpine), a distinct neighboring
plant: the same plant-confusion trap of the Freeport complex appeared at
its three plants and was avoided at all three.

**Accumulated totals (tranches 1 + 2):** 125 units attributed, 9,623 MW,
30% of the MW in H2/H3 (was 17%). Identified Siemens fleet rises to
8 units and 710 MW: the two W501B of Comanche (170 MW, 1973), the first
PACE plant installed, join the W501 of Clark and Newman. The remaining
attributed fleet is competitor: GE Vernova 105 units / 7,868 MW and ABB
(Alstom legacy) 12 / 1,045 MW.

New mixed plants treated per unit: Jackson and Oswald have six
LM6000 and one 7EA each; the split was applied by the unit's capacity
(the largest is the 7EA) and checked against the license descriptions.

## Service holder (src/service_holders.py, table service_holders.csv)

The 30 plants at the top researched. Holder located at 8, partial
evidence at 2, not located at 20:

- **Midland (MCV):** LTSA with GE International since 2002 (contract at
  the SEC), confirmed by Fitch until final maturity; own operation.
  ABB machine, GE service: the most documented third-party case in the base.
- **Linden:** NAES (current O&M, NAES's own job postings); GE International
  operated the plant under the 2000 O&M agreement.
- **Tait:** NAES (O&M of the Kimura Project).
- **West Lorain:** IHI Power Services (O&M since 2019).
- **Colorado Bend:** EthosEnergy and NAES (O&M).
- **Georgetown:** AES Indiana (operator's O&M).
- **JM Shafer:** contracts by scope, TransCanada Turbines (hot section
  overhaul) and EthosEnergy (controls); Tri-State operation.
- **Midway Sunset:** relationship with the OEM through GE upgrade contracts.
- Partials: Oyster Creek VIII (PSM installed a combustion system in 2003)
  and Watson (operation integrated with the owner; GE did a controls upgrade).

Reading: where the holder is public, the pattern repeats, independents
(NAES, IHI, EthosEnergy) operate and maintain third-party plants at large
scale, and the OEM appears via LTSA even on another manufacturer's machine.
It is the addressable service market outside the own fleet, now with
names per plant instead of a generic thesis.

## New signal (src/signals.py)

The pass found a plant signal that was missing: Tri-State proposes,
in its resource plan under evaluation at the Colorado PUC, replacing the
five turbines of JM Shafer (272 to 281 MW). The record rises to
12 signals (6 plant) and the hot units under a plant signal go from
37 to 42 (2,978 MW).

## Files

- `data/processed/plant_attribution.csv` (now with the tranche column)
- `data/processed/service_holders.csv`
- `output/fase2/unidades-atribuidas.csv` (regenerated)
- Panel updated and verified: attribution KPIs 9,623 MW (30%),
  Siemens 710 MW, 42 units under signal; plant explorer shows the
  service holder.
