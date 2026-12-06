# Tasks: Phase 1, Data gathering and cleaning (Colombia)

## Setup
- [ ] T01 Create repo structure: data/raw, data/clean, src/, notebooks/, data/SOURCES.md, DECISIONS.md, requirements.txt

## Source scouting
- [ ] T02 Survey data sources and compare them in data/SOURCES.md. Candidates to check: XM (grid and market operator, incl. its public data API / Sinergox), UPME (planning, demand projections), SIEL, renewables.ninja, ERA5, IDEAM (hydrology), Global Energy Monitor / national plant registries. Note coverage, resolution, access, licence.
- [ ] T03 Decide time resolution and study period (default proposal: hourly, recent 5 full years). Log the reasoning in DECISIONS.md.

## Demand
- [ ] T04 Download national hourly demand for the study period
- [ ] T05 Clean demand: gaps, duplicates, outliers, time zone. Produce data/clean/demand_hourly.csv
- [ ] T06 Check if regional demand split (by area or department) is available and usable

## Supply side
- [ ] T07 Build power plant list: name, technology, capacity, location, commissioning year
- [ ] T08 Hourly generation by technology (for later validation of the model)
- [ ] T09 Solar and wind capacity factor profiles for the relevant regions (e.g. La Guajira for wind)
- [ ] T10 Hydro inflows / reservoir data, and how they relate to El Niño / La Niña years

## Grid and prices
- [ ] T11 Transmission network: what topology data is public, and at which level of detail
- [ ] T12 Hourly spot price (precio de bolsa) for validation

## Wrap-up
- [ ] T13 Quality check notebook: plots of every clean dataset, summary of gaps and fixes
- [ ] T14 Short summary in TASKS.md: what is ready for modelling, what is missing, suggested next phase

## Blocked
(none yet)
