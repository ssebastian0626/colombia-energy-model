# Decision Log

One entry per decision. Newest at the bottom.

## Template
### D00 Title
- Task: T..
- Chosen:
- Alternatives considered:
- Why:
- Would change if:

### D01 Primary data sources
- Task: T02
- Chosen: XM API for demand, generation, price and hydro; ERA5 for weather; Global Energy Monitor for plant locations.
- Alternatives considered: UPME and SIEL (did not connect), IDEAM stations, renewables.ninja.
- Why: XM is the market operator, needs no key and has hourly data. ERA5 needs no account and allows commercial reuse with attribution.
- Would change if: UPME publishes something XM lacks, or you accept non-commercial terms and want ready-made renewables.ninja profiles.

### D02 Study period and resolution
- Task: T03
- Chosen: hourly, 2021-01-01 to 2025-12-31, local time (UTC-5) with UTC stored too.
- Alternatives considered: 2019-2025 (adds the pandemic years), 2020-2024.
- Why: five complete years, covering La Niña (2021-22) and El Niño (2023-24). Avoids the 2020 lockdown demand drop.
- Would change if: hydro scenarios need a longer inflow record (daily inflows can be extended cheaply).

### D03 XM data is not committed to the repository
- Task: T02
- Chosen: commit scripts and quality reports; `data/raw/xm/` and XM-derived clean files stay out of git.
- Alternatives considered: commit everything.
- Why: the repository is public and XM's terms forbid redistribution without authorisation. Scripts rebuild the data.
- Would change if: XM gives permission, or the repository becomes private.

### D04 Demand definition
- Task: T05
- Chosen: `DemaCome` minus exports.
- Alternatives considered: `DemaReal` (end users only), `DemaCome` including exports.
- Why: generators must cover losses too, and this equals generation + imports - exports. It matches XM's daily system demand. Exports stay in a separate column.
- Would change if: the model represents transmission losses itself (then use `DemaReal`) or Ecuador as a node.

### D05 Regional demand
- Task: T06
- Chosen: use the market-area series as hourly shares, scaled to the national total.
- Alternatives considered: absolute regional values; a split by department.
- Why: the areas do not quite add up to the national figure, and XM publishes no department split.
- Would change if: the network model needs a finer or different zoning (map areas to nodes in T11).

### D06 Generation by technology
- Task: T08
- Chosen: sum per-plant series by fuel; cogeneration goes to its fuel (mostly bagasse, so `biomass`).
- Alternatives considered: XM's system total (no technology split); keeping per-plant series.
- Why: matches the system total exactly and is what model validation needs.
- Would change if: unit-level validation is needed, or cogeneration should be its own class.

### D07 Hydro data stays daily
- Task: T10
- Chosen: daily inflow and storage in energy units.
- Alternatives considered: interpolating to hourly.
- Why: XM publishes daily values; hourly values would be invented. The model can spread inflows evenly within a day.
- Would change if: an hourly inflow source appears.

### D08 Weather data for capacity factors
- Task: T09
- Chosen: ERA5 from the NCAR archive on AWS, converted with simple, documented PV and turbine models.
- Alternatives considered: renewables.ninja (needs an account, non-commercial licence); ARCO-ERA5 on Google (each hour is one global chunk, far too much to download).
- Why: open licence, no key, and only the Colombia region has to be read.
- Would change if: wind results matter for conclusions (then use a finer wind atlas to bias-correct, or compare with renewables.ninja).

### D09 PV assumptions and sites
- Task: T09
- Chosen: DC/AC ratio 1.3 on a horizontal-panel model; representative points per region.
- Alternatives considered: no oversizing (mean 0.17, well below measured); single-axis tracking; multiplying by a fitted factor.
- Why: oversizing is standard practice and brings the mean close to XM's measured fleet. It was chosen with that comparison in view, so it is not an independent validation.
- Would change if: plant coordinates and mounting types become available.

### D10 Plant list source
- Task: T07
- Chosen: Paratec, with fuels from its thermal table and XM codes matched by name.
- Alternatives considered: XM's `ListadoRecursos` (no coordinates); Global Energy Monitor (form with personal details, project-level).
- Why: official, unit-level, has coordinates, capacity and dates.
- Would change if: locations are needed for the 123 plants without them (cross-check with Global Energy Monitor).

### D11 Network data
- Task: T11
- Chosen: substations and lines as published, no estimated electrical parameters.
- Alternatives considered: OpenStreetMap topology; filling R/X from standard line types now.
- Why: estimates belong in the modelling phase. For a first model, a few zones with transfer limits is likely enough.
- Would change if: a power flow is needed (assign PyPSA standard line types by voltage, or ask XM/UPME for parameters).

### D12 El Nino / La Nina definition
- Task: T10
- Chosen: NOAA ONI with the 5-season rule.
- Alternatives considered: inflow-based dry/wet labels; MEI index.
- Why: standard, public, independent of the Colombian data it explains.
- Would change if: scenarios need wet/dry years defined directly from inflows.

### D13 One-node dispatch design
- Task: Phase 2 (requested after T14; replaces "no optimisation yet" in CLAUDE.md for `src/model/`)
- Chosen: single bus, offer prices and declared availability for thermal, one hydro reservoir, solar, wind and small plants fixed at observed output; two inflow cases.
- Alternatives considered: assumed fuel costs and heat rates; modelling solar from capacity factors; only calibrated inflows.
- Why: uses market data instead of assumptions, and isolates the hydro-thermal trade-off. Showing both inflow cases keeps the calibration visible.
- Would change if: scenarios need new solar and wind (then use capacity factors and costs).
