# Quality report — fleet base (ingestion 2026-12-12)

- Source: EIA-860 2024 file (published in September 2025)
- Collected: 2026-12-11
- Code: ingest_eia860.py v1.0 (2026-12-12)
- Scope: status OP, natural gas (NG), prime mover GT/CT, 4 to 100 MW per generator

## The scope funnel

| Step | Units |
|---|---|
| Generators on the Operable sheet | 26,856 |
| Status = OP (in operation) | 24,662 |
| Energy source 1 = NG (natural gas) | 6,339 |
| Prime mover GT or CT | 3,310 |
| Nameplate capacity between 4 and 100 MW | 1,912 |

## The resulting base

- **1,912 units**, in **775 plants**, from **547 legal entities** (512 corporate groups)
- **97.0 GW** of summed nameplate capacity
- By prime mover: 1,549 GT (simple cycle) and 363 CT (combined cycle)
- Years of entry into operation: 1957 to 2024
- Units with 20 years or more: 1,394 (72.9% of the fleet); with 30 years or more: 662

### Top 5 states

- CA: 265 units
- TX: 249 units
- NY: 117 units
- IL: 95 units
- MI: 79 units

### Largest groups (after the rollup)

- Tennessee Valley Authority: 55 units, 4,216.0 MW
- Berkshire Hathaway Energy: 54 units, 2,770.1 MW
- Duke Energy: 50 units, 3,966.6 MW
- ProEnergy Services: 50 units, 3,025.0 MW
- U S Power Generating Company LLC: 33 units, 687.0 MW

## Control results

- **C-01 Key (plant_id, generator_id) unique — PASS**: 0 duplicate key(s) in 1,912 units.
- **C-02 No unit outside the scope — PASS**: 0 unit(s) outside the scope.
- **C-03 Completeness: operator_id / operator_name_raw — PASS**: 0 unit(s) with null (0.00%) in 1,912.
- **C-04 Completeness: nameplate_mw — PASS**: 0 unit(s) with null (0.00%) in 1,912.
- **C-05 Completeness: operating_year — PASS**: 0 unit(s) with null (0.00%) in 1,912.
- **C-06 Completeness: state / latitude / longitude — PASS**: 0 unit(s) with null (0.00%) in 1,912.
- **C-07 operating_year between 1950 and the file year — PASS**: 0 unit(s) outside the range; observed years: 1957 to 2024.
- **C-08 nameplate_mw greater than zero and within the band — PASS**: 0 unit(s) with capacity <= 0; observed band: 4.0 to 100.0 MW.
- **C-09 Every unit has a corresponding plant in the plant file — PASS**: 0 unit(s) without a match in the plant file (latitude/longitude missing).
- **C-10 Every operator_id has exactly one canonical operator_name — PASS**: 0 operator_id(s) with more than one canonical name; 0 unit(s) without group mapping.
- **C-11 Scope sum per plant does not exceed the plant's operable capacity — PASS**: 0 plant(s) in violation in 12,854 plants. Note: the plant file does not carry a declared total capacity; the control compares with the sum of the plant's operable generators in the generator file (subset consistency).
- **C-12 List of name variants per operator published — PASS**: 16 group(s) with more than one legal entity (51 entities in multi-entity groups); full list in data/processed/fleet_operators.csv. No Utility ID with more than one raw name (legal level clean). 394 units (20.6%) receive a group name different from the legal name: 332 in multi-entity groups and the rest in single-entity groups renamed to the parent.
- **C-13 Operators with a single unit flagged for manual review — ATTENTION**: 210 operator(s) with a single unit in the scope (risk of spelling error in the source; list in the report).

## Inconsistencies treated

- Formosa Plastics Corp appears with two Utility IDs (6541 and 6564): two legal entities with the same name. The base's key is the ID, never the name; the two entities stay separate and the group is the name itself in both cases.
- C-11: the EIA-860 plant file does not carry a declared total capacity per plant, so the control was implemented as subset consistency (scope sum <= sum of the plant's operable generators). No violation.
- C-13: operators with a single unit listed below for manual review; none was excluded or merged without evidence.

## Operators with a single unit (C-13, manual review)

- 429 — Occidental Permian Ltd (group: Occidental Permian Ltd), 23.4 MW, TX
- 623 — Anheuser-Busch Inc (group: Anheuser-Busch Inc), 8.7 MW, FL
- 744 — McKinley Paper (group: McKinley Paper), 60.5 MW, WI
- 772 — Archer Daniels Midland Co (group: Archer Daniels Midland Co), 38.5 MW, IA
- 914 — Total Petrochemicals USA Inc (group: Total Petrochemicals USA Inc), 38.4 MW, TX
- 965 — Atlantic Municipal Utilities (group: Atlantic Municipal Utilities), 10.0 MW, IA
- 1268 — Bayswater Peaking Facility LLC (group: Bayswater Peaking Facility LLC), 60.5 MW, NY
- 1692 — Big Rivers Electric Corp (group: Big Rivers Electric Corp), 98.8 MW, KY
- 2468 — Bucknell University (group: Bucknell University), 4.7 MW, PA
- 2507 — City of Burbank Water and Power (group: City of Burbank Water and Power), 60.5 MW, CA
- 2844 — Department of the Navy (group: Department of the Navy), 5.3 MW, CA
- 2865 — Calpine Corp-King City (group: Calpine), 47.3 MW, CA
- 2871 — OLS Energy-Agnews Inc. (group: OLS Energy-Agnews Inc.), 24.4 MW, CA
- 2874 — Gilroy Energy Center for Riverview (group: Gilroy Energy Center for Riverview), 47.0 MW, CA
- 2938 — Calpine King City Cogen LLC (group: Calpine), 90.8 MW, CA
- 3084 — Carson Cogeneration Co (group: Carson Cogeneration Co), 45.3 MW, CA
- 3085 — Carthage Energy LLC (group: Carthage Energy LLC), 40.9 MW, NY
- 3249 — Central Hudson Gas & Elec Corp (group: Central Hudson Gas & Elec Corp), 21.3 MW, NY
- 3265 — Cleco Power LLC (group: Cleco Power LLC), 42.2 MW, LA
- 3355 — City of Chanute (group: City of Chanute), 60.0 MW, KS
- 3432 — Ticona Polymers Inc (group: Ticona Polymers Inc), 44.2 MW, TX
- 3476 — DTE San Diego COGEN Inc. (group: DTE Energy), 4.8 MW, CA
- 3662 — Citrus World Inc (group: Citrus World Inc), 7.2 MW, FL
- 4226 — Consolidated Edison Co-NY Inc (group: Consolidated Edison Co-NY Inc), 17.1 MW, NY
- 4363 — Corn Belt Power Coop (group: Corn Belt Power Coop), 81.6 MW, IA
- 5336 — City of Dover - (OH) (group: City of Dover - (OH)), 19.5 MW, OH
- 5530 — E F Kenilworth LLC (group: E F Kenilworth LLC), 22.0 MW, NJ
- 5532 — E I Colton LLC (group: E I Colton LLC), 60.5 MW, CA
- 5533 — EF Oxnard, LLC (group: EF Oxnard, LLC), 48.5 MW, CA
- 5989 — Erving Paper Mills Inc (group: Erving Paper Mills Inc), 5.6 MW, MA
- 6088 — Exxon Mobil Corp (group: Exxon Mobil Corp), 85.3 MW, LA
- 6090 — ExxonMobil Oil Corp (group: ExxonMobil Oil Corp), 38.6 MW, TX
- 6204 — City of Farmington - (NM) (group: City of Farmington - (NM)), 40.0 MW, NM
- 6426 — Flint Hills Resources Corpus Christi LLC (group: Flint Hills Resources Corpus Christi LLC), 47.0 MW, TX
- 6564 — Formosa Plastics Corp (group: Formosa Plastics Corp), 38.8 MW, LA
- 6567 — Florida Municipal Power Agency (group: Florida Municipal Power Agency), 82.0 MW, FL
- 6636 — Foss Manufacturing Company LLC (group: Foss Manufacturing Company LLC), 5.0 MW, NH
- 6667 — Ergon Refining Inc (group: Ergon Refining Inc), 4.8 MW, MS
- 6775 — Village of Freeport - (NY) (group: Village of Freeport - (NY)), 60.5 MW, NY
- 6779 — City of Fremont - (NE) (group: City of Fremont - (NE)), 40.0 MW, NE
- 6833 — Cherokee County Cogen Partners LLC (group: Cherokee County Cogen Partners LLC), 76.5 MW, SC
- 6838 — Rensselaer Generating LLC (group: Rensselaer Generating LLC), 49.2 MW, NY
- 6839 — City of Fulton - (MO) (group: City of Fulton - (MO)), 21.2 MW, MO
- 6958 — City of Garland - (TX) (group: City of Garland - (TX)), 82.7 MW, TX
- 7209 — The Gillette Company (group: The Gillette Company), 7.2 MW, MA
- 7294 — City of Glendale - (CA) (group: City of Glendale - (CA)), 57.4 MW, CA
- 7726 — Sharp Grossmont Hospital (group: Sharp Grossmont Hospital), 4.5 MW, CA
- 7977 — City of Hamilton - (OH) (group: City of Hamilton - (OH)), 16.3 MW, OH
- 8303 — Harbor Cogeneration Co. (group: Harbor Cogeneration Co.), 82.3 MW, CA
- 8567 — City of Higginsville - (MO) (group: City of Higginsville - (MO)), 40.0 MW, MO
- 8683 — CSL Behring LLC (group: CSL Behring LLC), 4.2 MW, IL
- 9243 — Indeck-Yerkes Ltd Partnership (group: Indeck-Yerkes Ltd Partnership), 40.6 MW, NY
- 9244 — Indeck-Oswego Ltd Partnership (group: Indeck-Oswego Ltd Partnership), 41.2 MW, NY
- 9245 — Indeck-Energy Serv Silver Spg (group: Indeck-Energy Serv Silver Spg), 39.4 MW, NY
- 9261 — Indeck-Olean Ltd Partnership (group: Indeck-Olean Ltd Partnership), 46.0 MW, NY
- 9263 — Indeck-Corinth Ltd Partnership (group: Indeck-Corinth Ltd Partnership), 92.0 MW, NY
- 9297 — IPT SRI Cogeneration Inc (group: IPT SRI Cogeneration Inc), 6.0 MW, CA
- 9312 — IPC-Mansfield Mill (group: IPC-Mansfield Mill), 62.0 MW, LA
- 9645 — Jamestown Board of Public Util (group: Jamestown Board of Public Util), 47.3 MW, NY
- 10056 — City of Kaukauna (group: City of Kaukauna), 18.0 MW, WI
- 10337 — KES Kingsburg LP (group: KES Kingsburg LP), 23.1 MW, CA
- 10620 — City of Lake Worth Beach - (FL) (group: City of Lake Worth Beach - (FL)), 21.4 MW, FL
- 11233 — Louisiana Tech University (group: Louisiana Tech University), 7.5 MW, LA
- 11241 — Entergy Louisiana LLC (group: Entergy), 59.3 MW, LA
- 11249 — Louisville Gas & Electric Co (group: Louisville Gas & Electric Co), 32.6 MW, KY
- 11401 — Mars Wrigley Confectionery US, LLC (group: Mars Wrigley Confectionery US, LLC), 10.9 MW, NJ
- 11460 — City of Macon - (MO) (group: City of Macon - (MO)), 10.0 MW, MO
- 11571 — Manitowoc Public Utilities (group: Manitowoc Public Utilities), 24.5 MW, WI
- 11732 — City of Marshall - (MO) (group: City of Marshall - (MO)), 15.2 MW, MO
- 11740 — City of Marshfield - (WI) (group: City of Marshfield - (WI)), 60.4 MW, WI
- 11806 — Massachusetts Mun Wholes Electric Co (group: Massachusetts Mun Wholes Electric Co), 65.0 MW, MA
- 12222 — Mead Coated Board Inc (group: Mead Coated Board Inc), 25.0 MW, AL
- 12436 — Michigan State University (group: Michigan State University), 14.3 MW, MI
- 12455 — Michigan Power Limited Partnership (group: Michigan Power Limited Partnership), 80.1 MW, MI
- 12524 — Midwest Energy Inc - (KS) (group: Midwest Energy Inc - (KS)), 16.0 MW, KS
- 12667 — Minnesota Municipal Power Agny (group: Minnesota Municipal Power Agny), 49.0 MW, MN
- 12685 — Entergy Mississippi LLC (group: Entergy), 49.1 MW, MS
- 13192 — NRG Arthur Kill Operations Inc (group: NRG Energy), 18.0 MW, NY
- 13587 — Nissequoque Cogen Partners (group: Nissequoque Cogen Partners), 47.0 MW, NY
- 13809 — NorthWestern Energy - (SD) (group: NorthWestern Energy), 82.2 MW, SD
- 14182 — Sterling Power Partners LP (group: Sterling Power Partners LP), 47.7 MW, NY
- 14232 — Otter Tail Power Co (group: Otter Tail Power Co), 50.0 MW, MN
- 14246 — City of Owatonna - (MN) (group: City of Owatonna - (MN)), 19.0 MW, MN
- 14254 — Oxy Vinyls LP (group: Oxy Vinyls LP), 84.9 MW, TX
- 14265 — CamChino Leasing LLC (group: CamChino Leasing LLC), 23.5 MW, CA
- 14293 — Nalco Co (group: Nalco Co), 4.0 MW, IL
- 14928 — Pfizer Inc (group: Pfizer Inc), 10.0 MW, CT
- 15253 — Power City Partners LP (group: Power City Partners LP), 66.5 MW, NY
- 15343 — Primary Energy Recycling Holdings, LLC (group: Primary Energy Recycling Holdings, LLC), 42.0 MW, IN
- 16064 — Graphic Packaging International (group: Graphic Packaging International), 39.2 MW, LA
- 16506 — Salinas River Cogeneration Co (group: Salinas River Cogeneration Co), 38.9 MW, CA
- 16732 — San Jose State University Fclts Dev &Ops (group: San Jose State University Fclts Dev &Ops), 6.0 MW, CA
- 16839 — Seneca Power Partners LP (group: Seneca Power Partners LP), 47.7 MW, NY
- 17610 — WestRock Southeast, LLC (group: WestRock Southeast, LLC), 37.1 MW, GA
- 17897 — St Mary's Hospital (group: St Mary's Hospital), 4.7 MW, MN
- 18488 — City of Taunton (group: City of Taunton), 23.0 MW, MA
- 18986 — THUMS Long Beach Company (group: THUMS Long Beach Company), 57.4 MW, CA
- 19216 — Tropicana Products Inc (group: Tropicana Products Inc), 46.8 MW, FL
- 19351 — U S Gypsum Co (group: U S Gypsum Co), 5.8 MW, NY
- 19524 — University of California-LA (group: University of California-LA), 14.5 MW, CA
- 19588 — University of Michigan (group: University of Michigan), 15.5 MW, MI
- 19663 — Utah State University (group: Utah State University), 5.0 MW, UT
- 19676 — Valero Refining Co California (group: Valero Refining Co California), 49.9 MW, CA
- 19691 — Paulsboro Refining Company - LLC (group: Paulsboro Refining Company - LLC), 30.5 MW, NJ
- 20315 — City of Wellington - (KS) (group: City of Wellington - (KS)), 20.0 MW, KS
- 20813 — City of Winfield - (KS) (group: City of Winfield - (KS)), 11.0 MW, KS
- 20858 — WPPI Energy (group: WPPI Energy), 60.5 MW, WI
- 21095 — Public Serv Comm of Yazoo City (group: Public Serv Comm of Yazoo City), 16.5 MW, MS
- 21466 — University of Tennessee (group: University of Tennessee), 5.0 MW, TN
- 21621 — United Technologies (group: United Technologies), 25.8 MW, CT
- 21965 — New Mexico State University (group: New Mexico State University), 4.7 MW, NM
- 22142 — University of California Santa Cruz (group: University of California Santa Cruz), 4.4 MW, CA
- 22174 — PEI Power Corp (group: PEI Power Corp), 60.5 MW, PA
- 22269 — Goal Line LP (group: Goal Line LP), 41.2 MW, CA
- 22669 — U S Borax Inc (group: U S Borax Inc), 48.2 MW, CA
- 23955 — University of Massachusetts Medical (group: University of Massachusetts Medical), 7.5 MW, MA
- 24202 — Carr Street Generating Sta LP (group: Carr Street Generating Sta LP), 48.8 MW, NY
- 26253 — Louisiana Energy & Power Authority (group: Louisiana Energy & Power Authority), 57.0 MW, LA
- 32487 — Gaylord Entertainment Co (group: Gaylord Entertainment Co), 4.5 MW, TN
- 40575 — Utah Associated Mun Power Sys (group: Utah Associated Mun Power Sys), 65.0 MW, UT
- 40582 — Michigan Public Power Agency (group: Michigan Public Power Agency), 60.5 MW, MI
- 49778 — Mondelez Global, LLC (group: Mondelez Global, LLC), 4.7 MW, IL
- 49805 — Kennecott Utah Copper (group: Kennecott Utah Copper), 6.4 MW, UT
- 49837 — Pinelawn Power LLC (group: Pinelawn Power LLC), 50.0 MW, NY
- 49919 — Falcon Power Operating Company (group: Falcon Power Operating Company), 44.1 MW, AZ
- 49970 — Goose Haven Energy Center (group: Goose Haven Energy Center), 48.0 MW, CA
- 49971 — Creed Energy Center LLC (group: Creed Energy Center LLC), 48.0 MW, CA
- 50122 — CF Industries Nitrogen LLC (group: CF Industries Nitrogen LLC), 25.0 MW, MS
- 50136 — North American Energy Services (group: North American Energy Services), 48.7 MW, NY
- 54874 — Lea Power Partners LLC (group: Lea Power Partners LLC), 7.2 MW, NM
- 54899 — NAES Corporation - (DE) (group: NAES Corporation - (DE)), 45.1 MW, DE
- 55917 — National Institutes of Health (group: National Institutes of Health), 28.0 MW, MD
- 56143 — Fairfield University (group: Fairfield University), 4.5 MW, CT
- 56201 — Engie North America (group: Engie North America), 96.0 MW, CT
- 56427 — University of California Irvine (group: University of California Irvine), 13.5 MW, CA
- 56600 — Ascend Performance Materials LLC (group: Ascend Performance Materials LLC), 86.0 MW, FL
- 56606 — Calpine New Jersey Generation LLC (group: Calpine), 99.4 MW, NJ
- 56672 — Targa Co-Generation LLC (group: Targa Co-Generation LLC), 15.0 MW, TX
- 56835 — CSUCI Site Authority (group: CSUCI Site Authority), 23.5 MW, CA
- 56905 — Algonquin Power Sanger LLC (group: Algonquin Power Sanger LLC), 49.0 MW, CA
- 56968 — Oregon State University (group: Oregon State University), 5.5 MW, OR
- 57120 — OBP Cogen LLC (group: OBP Cogen LLC), 4.6 MW, NY
- 57160 — The Dow Chemical Company (group: The Dow Chemical Company), 89.9 MW, TX
- 57295 — DTE Calvert City LLC (group: DTE Energy), 26.7 MW, KY
- 57332 — Roquette America (group: Roquette America), 40.0 MW, IA
- 57341 — University of Minnesota Central Utilities (group: University of Minnesota Central Utilities), 21.0 MW, MN
- 57477 — Kern Oil & Refining Co (group: Kern Oil & Refining Co), 4.5 MW, CA
- 58089 — Adkins Energy LLC (group: Adkins Energy LLC), 5.0 MW, IL
- 58093 — Otter Creek Ethanol LLC - Poet Ashton (group: Otter Creek Ethanol LLC - Poet Ashton), 7.5 MW, IA
- 58100 — Middle Tennessee State University (group: Middle Tennessee State University), 5.0 MW, TN
- 58104 — California State University at Fullerton (group: California State University at Fullerton), 4.6 MW, CA
- 58113 — Texas A&M, Utilities & Energy Services (group: Texas A&M, Utilities & Energy Services), 34.1 MW, TX
- 58120 — Danbury Hospital (group: Danbury Hospital), 4.3 MW, CT
- 58138 — The Trustees of Smith College (group: The Trustees of Smith College), 5.3 MW, MA
- 58156 — Rand Whitney Containerboard L.P. (group: Rand Whitney Containerboard L.P.), 16.5 MW, CT
- 58172 — Energy Center Phoenix LLC (group: Energy Center Phoenix LLC), 7.9 MW, AZ
- 58264 — New-Indy, Oxnard LLC (group: New-Indy, Oxnard LLC), 29.0 MW, CA
- 58313 — The Andersons Albion Ethanol LLC (group: The Andersons Albion Ethanol LLC), 8.1 MW, MI
- 58337 — Lakeside Syracuse LLC (group: Lakeside Syracuse LLC), 65.5 MW, NY
- 58338 — Lakeside Beaver Falls LLC (group: Lakeside Beaver Falls LLC), 65.5 MW, NY
- 58365 — Petra Nova Power I LLC (group: Petra Nova Power I LLC), 82.2 MW, TX
- 58384 — Clemson University - Main Campus (group: Clemson University - Main Campus), 5.5 MW, SC
- 58487 — Montefiore Medical Center Moses Division (group: Montefiore Medical Center Moses Division), 5.3 MW, NY
- 58542 — Trustees of Princeton University (group: Trustees of Princeton University), 15.5 MW, NJ
- 58555 — The University of Utah (group: The University of Utah), 7.4 MW, UT
- 58607 — Frito Lay Incorporated Dayville (group: Frito Lay Incorporated Dayville), 4.6 MW, CT
- 58651 — Allegany Generating Station, LLC (group: Allegany Generating Station, LLC), 42.0 MW, NY
- 58959 — Freeport LNG Development L.P (group: Freeport LNG Development L.P), 87.0 MW, TX
- 59157 — The Methodist Hospital (group: The Methodist Hospital), 5.0 MW, TX
- 59218 — East. Michigan Univ. Heating Plant (group: East. Michigan Univ. Heating Plant), 7.8 MW, MI
- 59219 — Albany Medical Center (group: Albany Medical Center), 4.1 MW, NY
- 59222 — Qualcomm Incorporated (group: Qualcomm Incorporated), 4.6 MW, CA
- 59251 — Brigham Young Univ Idaho (group: Brigham Young Univ Idaho), 5.6 MW, ID
- 59636 — HP Hood LLC (group: HP Hood LLC), 15.0 MW, VA
- 59765 — Eight Flags Energy LLC (group: Eight Flags Energy LLC), 21.6 MW, FL
- 59879 — Greenleaf Energy LLC (group: Greenleaf Energy LLC), 49.5 MW, CA
- 60058 — Hollingsworth & Vose Co West Groton (group: Hollingsworth & Vose Co West Groton), 4.1 MW, MA
- 60134 — AltaGas Ripon Energy Inc. (group: AltaGas Ripon Energy Inc.), 49.5 MW, CA
- 60295 — University Of Arkansas (group: University Of Arkansas), 5.6 MW, AR
- 60444 — Argonne National Laboratory (group: Argonne National Laboratory), 6.3 MW, IL
- 60637 — Sentinel Peak Resources California, LLC (group: Sentinel Peak Resources California, LLC), 5.0 MW, CA
- 60741 — Fortistar Castleton Power (group: Fortistar Castleton Power), 47.0 MW, NY
- 60883 — NY - PRESBYTERIAN HOSPITAL- 68TH ST (group: NY - PRESBYTERIAN HOSPITAL- 68TH ST), 7.7 MW, NY
- 60890 — US Dept of Army, Garrison, APG (group: US Dept of Army, Garrison, APG), 7.9 MW, MD
- 61094 — NYU LANGONE HEALTH (group: NYU LANGONE HEALTH), 7.5 MW, NY
- 61143 — Bridge Energy LLC (group: Bridge Energy LLC), 4.0 MW, CA
- 61261 — Berkeley Cogeneration Facility (group: Berkeley Cogeneration Facility), 23.0 MW, CA
- 61332 — Sikorsky Aircraft Corporation (group: Sikorsky Aircraft Corporation), 9.2 MW, CT
- 61440 — Princeton Energy Center LLC (group: Princeton Energy Center LLC), 4.6 MW, NJ
- 61478 — Toray Plastics America (group: Toray Plastics America), 7.5 MW, RI
- 61499 — Georgia-Pacific Wood Products LLC (group: Georgia-Pacific Wood Products LLC), 7.2 MW, MS
- 62860 — COE Bridgewater LLC c/o Thor Equities, LLC (group: COE Bridgewater LLC c/o Thor Equities, LLC), 5.0 MW, NJ
- 63043 — Blossburg Power, LLC (group: Blossburg Power, LLC), 24.0 MW, PA
- 63045 — Warren Generation, LLC (group: Warren Generation, LLC), 53.1 MW, PA
- 63067 — Valero Wilmington (group: Valero Wilmington), 33.5 MW, CA
- 63113 — Architect of the Capitol, Capitol Power Plant (group: Architect of the Capitol, Capitol Power Plant), 7.5 MW, DC
- 63170 — Brigham Young University (BYU) (group: Brigham Young University (BYU)), 16.5 MW, UT
- 63209 — The George Washington University (group: The George Washington University), 4.6 MW, DC
- 63220 — ECP Uptown Campus LLC (group: ECP Uptown Campus LLC), 5.6 MW, PA
- 63360 — Camden Plant Holdings LLC (group: Camden Plant Holdings LLC), 95.2 MW, NJ
- 63844 — Ellwood Power, LLC (group: Ellwood Power, LLC), 58.0 MW, CA
- 63875 — DTE Atlantic, LLC (group: DTE Energy), 7.5 MW, NJ
- 63997 — Western Power and Steam II LLC (group: Western Power and Steam II LLC), 27.7 MW, CA
- 64125 — Ada Cogeneration LLC (group: Ada Cogeneration LLC), 23.0 MW, MI
- 64580 — BioUrja Renewables LLC (group: BioUrja Renewables LLC), 18.0 MW, IL
- 64730 — Flint Hills Resources Pine Bend, LLC (group: Flint Hills Resources Pine Bend, LLC), 60.5 MW, MN
- 64837 — Kansas Ethanol, LLC (group: Kansas Ethanol, LLC), 13.5 MW, KS
- 65160 — Norton Powerhouse 2 (group: Norton Powerhouse 2), 4.6 MW, MA
- 66605 — MPH AL Pierce, LLC (group: MPH AL Pierce, LLC), 84.0 MW, CT
- 66866 — University of Massachusetts Amherst (group: University of Massachusetts Amherst), 11.0 MW, MA

## Multi-entity groups (C-12, rollup audit)

Groups with more than one legal entity; the full list per group is in data/processed/fleet_operators.csv.

- **Calpine** (7 entities): Calpine Corp-King City; Calpine Corp-Yuba City; Calpine Eastern Corp; Calpine Gilroy Cogen LP; Calpine Greenleaf Holding, Inc.; Calpine King City Cogen LLC; Calpine New Jersey Generation LLC
- **Duke Energy** (6 entities): Duke Energy Carolinas, LLC; Duke Energy Florida, LLC; Duke Energy Indiana, LLC; Duke Energy Kentucky Inc; Duke Energy Ohio Inc; Duke Energy Progress - (NC)
- **DTE Energy** (5 entities): DTE Ashtabula, LLC; DTE Atlantic, LLC; DTE Calvert City LLC; DTE Electric Company; DTE San Diego COGEN Inc.
- **Berkshire Hathaway Energy** (4 entities): MidAmerican Energy Co; Nevada Power Co; PacifiCorp; Sierra Pacific Power Co
- **Evergy** (4 entities): Evergy Kansas Central, Inc; Evergy Kansas South, Inc; Evergy Metro; Evergy Missouri West
- **Southern Company** (3 entities): Alabama Power Co; Mississippi Power Co; Southern Power Co
- **Entergy** (3 entities): Entergy Louisiana LLC; Entergy Mississippi LLC; Entergy Texas Inc.
- **Xcel Energy** (3 entities): Northern States Power Co - Minnesota; Public Service Co of Colorado; Southwestern Public Service Co
- **Dominion Energy** (2 entities): Dominion Energy South Carolina, Inc; Virginia Electric & Power Co
- **American Electric Power (AEP)** (2 entities): Appalachian Power Co; Public Service Co of Oklahoma
- **Black Hills Energy** (2 entities): Black Hills Power, Inc.; Black Hills Service Company LLC
- **CMS Energy** (2 entities): CMS Generation MI Power LLC; Consumers Energy Co - (MI)
- **NRG Energy** (2 entities): NRG Arthur Kill Operations Inc; NRG Texas Power LLC
- **Formosa Plastics Corp** (2 entities): Formosa Plastics Corp
- **NorthWestern Energy** (2 entities): NorthWestern Energy (MT wind/thermal); NorthWestern Energy - (SD)
- **Vistra** (2 entities): Luminant Dick's Creek; Luminant Generation Company LLC
