"""T09: hourly solar and wind capacity factors (0-1) at representative sites, from ERA5."""
import numpy as np
import pandas as pd

import xm_api
from download_era5 import OUT

# name: (latitude, longitude). Representative points, not plant coordinates.
SOLAR = {"la_guajira": (11.50, -72.75), "cesar": (10.00, -73.50), "atlantico": (10.75, -75.00),
         "cordoba": (8.75, -75.75), "tolima": (4.25, -74.75), "valle": (3.50, -76.50), "meta": (4.00, -73.50)}
WIND = {"la_guajira_north": (12.25, -71.75), "la_guajira_south": (11.75, -72.25),
        "offshore_atlantico": (11.25, -75.25)}

PERFORMANCE_RATIO, TEMP_COEFF = 0.86, -0.004  # PV system losses; per kelvin above 25 C
DC_AC_RATIO = 1.3  # panel (DC) capacity per unit of grid (AC) capacity; output clips at 1
CUT_IN, RATED, CUT_OUT, WIND_LOSSES = 3.0, 12.0, 25.0, 0.10  # generic turbine, m/s


def read(name, sites):
    """Hourly series (UTC) of one variable at each site's nearest grid cell."""
    parts = []
    for path in sorted(OUT.glob(f"{name}_*.npz")):
        if ".tmp" in path.name:
            continue
        z = np.load(path)
        values = {}
        for site, (lat, lon) in sites.items():
            i, j = np.abs(z["lat"] - lat).argmin(), np.abs(z["lon"] - (lon % 360)).argmin()
            values[site] = z["data"][:, i, j]
        parts.append(pd.DataFrame(values, index=pd.DatetimeIndex(z["time"])))
    df = pd.concat(parts).sort_index()
    assert not df.index.duplicated().any(), f"duplicate times in {name}"
    return df


def on_local_hours(df, first_offset):
    """Select rows for each local hour start t: UTC time = t + 5 h + first_offset."""
    utc = xm_api.full_hours() + pd.Timedelta(hours=5 + first_offset)
    out = df.reindex(utc)
    assert out.notna().all().all(), "missing ERA5 hours"
    out.index = xm_api.full_hours()
    return out


def hour_mean(df):
    """Instantaneous fields: average the values at the start and end of the hour."""
    return (on_local_hours(df, 0) + on_local_hours(df, 1)) / 2


def solar():
    irradiance = on_local_hours(read("ssrd", SOLAR), 1) / 3600  # J/m2 over the previous hour -> W/m2
    air = hour_mean(read("t2m", SOLAR)) - 273.15
    cell = air + 0.03 * irradiance
    cf = DC_AC_RATIO * irradiance / 1000 * PERFORMANCE_RATIO * (1 + TEMP_COEFF * (cell - 25))
    return cf.clip(0, 1)


def power_curve(speed):
    cf = ((speed**3 - CUT_IN**3) / (RATED**3 - CUT_IN**3)).clip(0, 1)
    return np.where((speed < CUT_IN) | (speed >= CUT_OUT), 0, cf) * (1 - WIND_LOSSES)


def wind():
    u, v = read("u100", WIND), read("v100", WIND)
    speed = np.sqrt(u**2 + v**2)
    start, end = on_local_hours(speed, 0), on_local_hours(speed, 1)
    cf = (power_curve(start) + power_curve(end)) / 2
    return pd.DataFrame(cf, index=start.index, columns=speed.columns), (start + end) / 2


def measured_solar():
    """Fleet capacity factor of XM's metered solar plants."""
    from clean_generation import plant_register
    reg = plant_register()
    codes = reg[reg["EnerSource"] == "RAD SOLAR"].index
    cap = xm_api.daily("CapEfecNeta", "Recurso")
    cap = cap[cap["code"].isin(codes)].assign(mw=lambda d: d["value"].astype(float) / 1000)
    gen = xm_api.hourly("Gene", "Recurso")
    # Match on plant AND day: plants in commissioning generate before their capacity is registered.
    gen = gen.merge(cap[["code", "date", "mw"]], on=["code", "date"], suffixes=("", "_cap"))
    daily = gen.groupby(["code", "date"]).agg(mwh=("value", lambda v: v.sum() / 1000), mw=("mw", "first"))
    # Drop plant-days far below or above plausible output (outages, ramp-up, wrong capacity).
    ok = daily[(daily["mwh"] / (24 * daily["mw"])).between(0.05, 0.40)].index
    gen = gen.set_index(["code", "date"]).loc[lambda d: d.index.isin(ok)]
    by_hour = gen.groupby("timestamp_local")
    return (by_hour["value"].sum() / 1000 / by_hour["mw"].sum()).reindex(xm_api.full_hours()).fillna(0)


if __name__ == "__main__":
    pv, (wt, speed) = solar(), wind()
    out = pd.concat([pv.add_prefix("solar_"), wt.add_prefix("wind_")], axis=1)
    assert out.notna().all().all() and out.min().min() >= 0 and out.max().max() <= 1
    xm_api.add_utc(out.round(4).rename_axis("timestamp_local").reset_index()).to_csv(
        xm_api.CLEAN / "capacity_factors_hourly.csv", index=False)
    print("annual mean capacity factor")
    print(out.resample("YS").mean().round(3).T.to_string())
    print("mean wind speed 100 m, m/s", speed.mean().round(2).to_dict())
    obs, mod = measured_solar(), pv.mean(axis=1)
    both = pd.DataFrame({"measured": obs, "model": mod})
    print("solar validation, annual means\n", both.resample("YS").mean().round(3))
    print("by hour 2025\n", both.loc["2025"].groupby(both.loc["2025"].index.hour).mean().round(3).to_string())
    print("hourly correlation", both.corr().iloc[0, 1].round(3), "daily", both.resample("D").mean().corr().iloc[0, 1].round(3))
