# Data sources

## Survey (T02, checked 2026-12-22)

| Source | What it offers | Coverage / resolution | Access | Licence / terms | Verdict |
|---|---|---|---|---|---|
| XM API (`servapibi.xm.com.co`) | Demand, generation per plant, spot price, inflows, reservoirs, plant list | Hourly and daily; sampled 2019 and 2024 | REST, no key, max 31 days per request | [XM website terms](https://www.xm.com.co/legales/terminos-legales-del-sitio-web): no reuse licence granted; reproduction and distribution need authorisation. `pydataxm` client is MIT (code only) | **Primary** for demand, generation, price, hydro |
| Sinergox / Paratec / SiMEM (XM) | Dashboards, technical parameters of plants and grid, open-data portal | Varies | Web | Assume same as XM; not separately checked | Secondary; Paratec for T11 |
| UPME | Demand projections, expansion plans | Annual / monthly | `www1.upme.gov.co` did not connect; `www.upme.gov.co` not yet allowed | Not checked | Pending; not needed for historical data |
| SIEL | Sector statistics | Not checked | Did not connect | Not checked | Unavailable |
| renewables.ninja | Solar and wind capacity factors at any point | Hourly | 5 requests/day anonymous, 50/hour with free account ([docs](https://www.renewables.ninja/documentation)) | [CC BY-NC 4.0](https://renewables.ninja/about) | Option for T09, non-commercial only |
| ERA5 (ARCO-ERA5 on Google Cloud) | Wind at 100 m, solar radiation, temperature | Hourly, 0.25°, 1940 to 2026 | Public bucket, no key | Copernicus licence, attribution required | **Primary** for T09 |
| IDEAM | Hydrology and weather stations | Station level | Website loads; DHIME data portal failed over HTTPS | Not checked | Not needed: XM has inflows |
| Global Energy Monitor, Integrated Power Tracker | Plants with coordinates, status | Unit level | Download form on website | [CC BY 4.0](https://globalenergymonitor.org/projects/global-integrated-power-tracker/download-data/) | Locations for T07 |

## Datasets used

### XM raw downloads
- Source: XM API, `https://servapibi.xm.com.co`, endpoints `hourly`, `daily`, `lists`.
- Licence: XM website terms; not redistributed (DECISIONS.md D03).
- Downloaded: 2026-12-22 by `python src/download_xm.py` into `data/raw/xm/` (one gzipped JSON per metric and month).
- Coverage: 2021-01 to 2025-12. Exchange series (`ImpoEner`, `ExpoEner`) omit days without exchange.
- Known issues: XM can revise published values; cached months are not re-downloaded.

### data/clean/demand_hourly.csv
- Built by `src/clean_demand.py`. 43,824 hours, no gaps or duplicates.
- `demand_mw` = `DemaCome` - `ExpoEner`: domestic demand including transmission losses (= generation + imports - exports).
- `demand_real_mw` = `DemaReal` (end users, without those losses). `export_mw`, `import_mw`: international exchange.
- Time: `timestamp_local` is the start of the hour; XM's period 1 is read as 00:00-01:00.
- Checks: daily sums differ from XM's `DemaSIN` by 0.08% on average; 2 days differ by more than 1% (2022-05-13: -1.2%, 2024-09-17: -3.0%).
- Flags: 570 hours `unusual` (more than 15% from the median of the same weekday-hour within +/-4 weeks), mostly holidays. Values unchanged.
- Fill method: none needed. Missing exchange days are set to 0.

### data/clean/demand_regional_hourly.csv
- Built by `src/regional_demand.py` from `DemaCome` by commercialisation market (29 areas), regulated + unregulated.
- Areas are distribution markets, not departments.
- The areas sum to 98.6% of national demand on average (minimum 92.9%).
- Gaps, left empty: Guaviare 231 h, Valle del Sibundoy 141, Bajo Putumayo 88, Ruitoque 15, Popayan-Purace 5, Caqueta 4.

### data/clean/generation_hourly.csv
- Built by `src/clean_generation.py` from `Gene` per plant, grouped by the fuel in XM's plant register. MW, 43,824 hours.
- Check: sum over technologies equals XM's system total in every hour.
- Known issues: 17 plant codes are not in the current register and are grouped as `unknown` (under 0.1% of energy). The register gives one fuel per plant, so dual-fuel plants show their current fuel. Very small and self-generation solar may not be metered here.

### data/clean/price_hourly.csv
- Built by `src/clean_price.py` from `PrecBolsNaci`. Nominal COP/MWh, no inflation correction. 43,824 hours, no gaps.

### data/clean/hydro_daily.csv and reservoirs_daily.csv
- Built by `src/clean_hydro.py` from `AporEner`, `AporEnerMediHist`, `VoluUtilDiarEner`, `CapaUtilDiarEner`. Daily (source resolution), MWh.
- `inflow_share_of_mean` = inflow / XM's historical mean.
- `reservoirs_daily.csv`: 24 reservoirs. Flags: `outside_0_1` where stored volume exceeds useful capacity or is below 0, `missing` where a value is absent. Values unchanged, nothing filled.

### ERA5 raw downloads
- Source: NSF NCAR ERA5 archive on AWS (`nsf-ncar-era5.s3.amazonaws.com`): 100 m wind (u, v), 2 m temperature, surface solar radiation downwards.
- Licence: CC BY 4.0 / Copernicus licence; attribute ECMWF ERA5.
- Downloaded: 2026-12-22 by `python src/download_era5.py`, box 4.25S-13N, 79W-66.75W, 0.25 deg hourly, 1.2 GB in `data/raw/era5/` (not committed: size).

### data/clean/capacity_factors_hourly.csv
- Built by `src/capacity_factors.py`. 7 solar and 3 wind sites (representative points, see the script), 0-1, 43,824 hours.
- Solar: horizontal panels, performance ratio 0.86, temperature derate, DC/AC ratio 1.3. Wind: generic power curve (3 / 12 / 25 m/s), 10% losses, one grid cell per site.
- Solar check against XM's metered fleet: annual means 0.21-0.22 modelled vs 0.21-0.25 measured; hourly correlation 0.96, daily 0.51. The model is low in the morning and afternoon (no tracking). The measured series is filtered to plant-days with 5-40% capacity factor.
- Wind check is weak: only 3 small wind farms have metered output (roughly 0.4-0.65 in full years), and XM gives no capacity for them. ERA5 at 0.25 deg smooths coastal and terrain winds.
