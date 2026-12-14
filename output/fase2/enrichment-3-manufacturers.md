# Enrichment 3 — manufacturer and model, tranche 1 (12 December 2026)

Code: `src/attribute.py`. Reference table with sources: `data/processed/plant_attribution.csv`. Units with attribution applied: `output/fase2/unidades-atribuidas.csv`.

## Method

Attribution directed at the 15 plants at the top of the priority ranking (decision zones by hours, H2/H3). Each attribution requires a public source naming the manufacturer or model, recorded per plant with a confidence level. A plant researched without a source is marked as attempted and not attributed: partial coverage with confidence is worth more than total coverage with guesses.

## Result

- **10 of 15 plants attributed**: 72 units, 5,546 MW, 17% of the MW in the decision zone.
- **Siemens fleet identified: 6 units, 540 MW** — the four W501B6 of Clark (NV Energy) and the two W501 of the Newman PACE block, all machines of Westinghouse heritage (acquired by Siemens in 1998).
- **Competitor: 66 units, 5,006 MW**, with GE Vernova dominant (54 units, 3,961 MW) and one ABB case of Alstom heritage (Midland, 12 GT11N units, 1,045 MW).

## Cases that teach

- **Midland Cogeneration Venture**: Capital Power's acquisition note calls the machines "GE Type 11 NMC", but the technical sources show ABB GT11N turbines with a maintenance contract historically provided by GE. It is the portrait of service on a third-party fleet: whoever maintains is not whoever manufactured, and the correct attribution changes the commercial reading of the plant.
- **Newman (El Paso)**: mixed plant at the same address: two 1975 W501 Westinghouse (Siemens) and two 2009 GE 7E.03. Plant-level attribution would be wrong; the attribution was applied per unit (generator_id, capacity and year checked against the sources).
- **Clark (NV Energy)**: the plant also houses 12 Pratt & Whitney FT8 of 2008 and one GE of 1973; the scope of the attribution was restricted to the four W501B6 units that are in the decision zone.
- **PPG Powerhouse C**: the search returned RS Cogen, a neighboring 2002 plant in the same complex. Attributing RS Cogen's 501F to the 1977 Powerhouse C would be a plant error; it stayed not attributed, with the reason recorded.

## Not attributed in this tranche (with the reason in the reference table)

Madison (Duke, OH), Permian Basin (Vistra, TX), Sycamore Cogeneration (CA) and PPG Powerhouse C (LA).

## Reading

Even with 17% of hot MW attributed, the pattern is already visible: the decision zone of the Distributed fleet is dominated by GE machines of old heritage (7EA, 7E, MS7001B) and by third-party cases (ABB/Alstom). It is in this cut that the service-capture thesis lives: an aged competitor fleet, with accumulated hours, outside the Siemens installed base.
