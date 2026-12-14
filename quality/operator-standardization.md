# Operator standardization — design and result (11 December 2026)

## The design decision

Operator has two levels, and the base keeps both:

- **operator_legal**: the legal entity that operates the plant, identified by the EIA-860 Utility ID (the key is the ID, never the name).
- **operator_group**: the corporate group that owns the entity (the parent), which is the level at which the commercial decision happens.

## What the exploration found

- 547 Utility IDs and 546 names: no ID has more than one name, that is, **at the legal level EIA-860 is clean**; there were no duplicate spellings to correct.
- One instructive exception: Formosa Plastics Corp appears with two Utility IDs (6541 and 6564), the same name for two distinct legal entities. It is the practical proof of why the key is the ID and not the name.
- The real dirt was in the hierarchy: groups such as Duke Energy and Berkshire Hathaway Energy appear sliced into several legal entities, and any operator analysis without the rollup underestimates the largest fleet owners.

## The mapping

Versioned reference table in `data/processed/operator_mapping.csv` (utility_id, utility_name_raw, operator_group, basis). Built by identifying the parent of the relevant entities, with two recorded cautions:

- Similar names do not imply the same group: Southern California Edison belongs to Edison International (it is not Southern Company) and Southern Indiana Gas & Electric belongs to CenterPoint.
- Operating brands were resolved to the parent: Luminant is Vistra; Union Electric is Ameren; Northern States Power and Public Service Co of Colorado are Xcel; MidAmerican, PacifiCorp, Nevada Power and Sierra Pacific are Berkshire Hathaway Energy (the last two via NV Energy).

## Result

- 547 legal entities → **512 groups**
- **394 of the 1,912 units (21%)** now roll up to multi-entity groups
- Largest groups after the rollup: Tennessee Valley Authority 55 units (single entity), Berkshire Hathaway Energy 54 (4 entities), Duke Energy 50 (6 entities), ProEnergy Services 50, DTE Energy 31 (5 entities), Southern Company 27, NRG Energy 25, Evergy 21, Xcel Energy 20

## Declared limit

Mapping by name does not capture subsidiaries with project names (LLCs of groups such as LS Power whose assets do not carry the parent's name). That is why operator_group is a maintained reference table, with a basis field per record, and not an automatic rule: that is how master data works in a real company, and coverage grows by review, not by guessing.
