# Enrichment 4 — forward signals (12 December 2026)

Full record with sources: `data/processed/forward_signals.csv` (11 signals: 5 plant, 5 group, 1 sector). Code: `src/signals.py`.

## What this layer is for

Layers 1 to 3 describe the fleet's past and present: age, hours, owner, manufacturer. This layer records public decisions about the future, and it can **reclassify** a unit: the priority by hours says "old and well-run", the signal can say "decision already taken". In the commercial reading, the signal rules.

## The signal that changes the project: Johnsonville

The number 1 plant of the priority ranking, with 16 units of 1975 and 1,088 MW in the decision zone, was **retiring exactly those units**. TVA's 2019 modernization study recommended retiring and replacing Johnsonville units 1-16 (and Allen 1-20); six were retired in 2025 within the program, and the partial replacement was installed at the site itself: 10 GE Vernova LM6000VELOX packages.

**Update of 14 December 2026 (Guilherme's verification against the source):** TVA reversed the decision for most of the legacy fleet. On 7 November 2025, TVA published the final Environmental Assessment and the FONSI deciding to **keep units 1-10 in operation**, previously marked for retirement, in response to load growth; the 10 units preserve ~650 MW dispatchable and continue as peakers, with no defined deadline. Closed remain only the 6 retired in 2025. The plant is reclassified from "decided" to **partially open**: the 10 kept units are again candidates for service and life extension.

Without the signals layer, the radar would point the base's largest "opportunity" at a closed decision, with a competitor's contract. With the layer, Johnsonville became the example of why the signal exists, and the November 2025 reversal became the example of why the signal needs a date and a review: public decisions change, and the record has to change with them.

## The other plant signals

- **Newman (El Paso)**: contracted replacement. The Mitsubishi M501GAC (228 MW) was explicitly selected to replace the old units; the 1975 PACE block, which includes the two Siemens W501, has a residual window defined by the new machine's schedule.
- **T.H. Wharton (NRG)**: NRG proposed building two Siemens SGT6-5000F at the complex, while recycling the portfolio (sale of 4.9 GW to LS Power, purchase of modern assets). The 1970s GE 7B/E are on a replacement trajectory, and in the site's new build Siemens has already won.
- **Clark (NV Energy)**: regulatory testimony in the IRP dates the combined-cycle block (the W501B6) for retirement in 2033/2034, with no date in EIA-860. The plant's real commercial window is the ~8-year runway to there: life extension, modernization or run-to-retire is decided within it.
- **Permian Basin (Vistra)**: opposite signal. FID of September 2025 for +860 MW at the site by 2028, with no retirement of the five 1988-90 CTs. The site grows around the old machines.

## Group and sector signals

PacifiCorp (Berkshire Hathaway Energy) has gas retirements dated by plant to 2040; Southern Power has an upgrade program of ~400 MW on the existing fleet (2029-2031); Duke formalized an equipment alignment with GE Vernova; Evergy and APS are in dispatchable expansion mode, with no scheduled exit for the CTs of the scope. In the sector, EthosEnergy shows that third-party service already operates even Siemens plants (O&M of the Rhode Island State Energy Center, Jul 2025), while Siemens Energy's Gas Services orders grew 28% in fiscal year 2024.

## Coverage and the missing field

42 units above 24,000 estimated hours (2,978 MW) are under a plant signal (count redone on 14 Dec 2026, in the two-tier reading of docs/service-window.md); the rest are under group signals or with no signal collected. And the record exposes the next field the base does not have: **who holds each plant's service contract today**. It is the difference between knowing that a fleet will decide and knowing against whom the decision is disputed.
