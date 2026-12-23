# Tasks: Phase 1, Data gathering and cleaning (Colombia)

## Setup
- [x] T01 Create repo structure: data/raw, data/clean, src/, notebooks/, data/SOURCES.md, DECISIONS.md, requirements.txt

## Source scouting
- [x] T02 Survey data sources and compare them in data/SOURCES.md. Candidates to check: XM (grid and market operator, incl. its public data API / Sinergox), UPME (planning, demand projections), SIEL, renewables.ninja, ERA5, IDEAM (hydrology), Global Energy Monitor / national plant registries. Note coverage, resolution, access, licence.
- [x] T03 Decide time resolution and study period (default proposal: hourly, recent 5 full years). Log the reasoning in DECISIONS.md.

## Demand
- [x] T04 Download national hourly demand for the study period
- [x] T05 Clean demand: gaps, duplicates, outliers, time zone. Produce data/clean/demand_hourly.csv
- [x] T06 Check if regional demand split (by area or department) is available and usable

## Supply side
- [x] T07 Build power plant list: name, technology, capacity, location, commissioning year
- [x] T08 Hourly generation by technology (for later validation of the model)
- [x] T09 Solar and wind capacity factor profiles for the relevant regions (e.g. La Guajira for wind)
- [x] T10 Hydro inflows / reservoir data, and how they relate to El Niño / La Niña years

## Grid and prices
- [x] T11 Transmission network: what topology data is public, and at which level of detail
- [x] T12 Hourly spot price (precio de bolsa) for validation

## Wrap-up
- [x] T13 Quality check notebook: plots of every clean dataset, summary of gaps and fixes
- [x] T14 Short summary in TASKS.md: what is ready for modelling, what is missing, suggested next phase

## Phase 2
- [x] P01 One-node hourly dispatch for 2021-2025, compared with observed generation and price (see MODEL.md)

## Blocked
Nothing blocks the tasks above. Not reachable or not used: SIEL, `www1.upme.gov.co`, IDEAM DHIME (none needed so far).

## Summary (T14, 2026-12-23)

**Ready for modelling (2021-2025)**
- Hourly: national demand, demand by 29 market areas, generation by technology, spot price, solar (7 sites) and wind (3 sites) capacity factors.
- Daily: hydro inflows and storage, national and for 24 reservoirs. Monthly: El Nino / La Nina labels.
- Snapshot: 692 power plants; 444 substations and 812 lines.

**Missing before an optimisation model**
- Costs: fuel prices, thermal heat rates, investment and O&M costs.
- Hydro links: which plant draws from which reservoir, run-of-river vs storage, turbine conversion factors, inflow per plant.
- Grid: line resistance/reactance, or zone-to-zone transfer limits.
- Ecuador exchange capacity; demand projections (UPME) for future scenarios.

**Weak points to check**
- Wind profiles are barely validated (3 small wind farms).
- Solar capacity in Paratec (2,181 MW by end 2025) differs from XM's effective capacity (1,659 MW).
- 123 plants have no coordinates; 7 solar sites are representative points, not plant locations.

**Suggested next phase**
1. One-node PyPSA model for one year, hydro as a single reservoir, dispatch only; compare with `generation_hourly.csv` and `price_hourly.csv`.
2. Add fuel prices and heat rates, then an El Nino year against a La Nina year.
3. Split into a few zones with transfer limits.
4. Capacity expansion scenarios.
