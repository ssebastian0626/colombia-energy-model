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
