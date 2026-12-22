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
