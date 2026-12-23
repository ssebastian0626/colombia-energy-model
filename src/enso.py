"""T10: label months as El Nino / La Nina (NOAA ONI) and relate them to hydro inflows."""
import io

import pandas as pd
import requests

import xm_api

URL = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"
RAW = xm_api.ROOT / "data" / "raw" / "noaa" / "oni.ascii.txt"
SEASONS = "DJF JFM FMA MAM AMJ MJJ JJA JAS ASO SON OND NDJ".split()  # centre month 1..12


def oni():
    if not RAW.exists():
        RAW.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(URL, timeout=60)
        r.raise_for_status()
        RAW.write_text(r.text)
    d = pd.read_csv(io.StringIO(RAW.read_text()), sep=r"\s+")
    d["month"] = [pd.Timestamp(y, SEASONS.index(s) + 1, 1) for y, s in zip(d["YR"], d["SEAS"])]
    d = d.set_index("month")["ANOM"].rename("oni")
    # NOAA's rule: an episode needs 5 consecutive overlapping seasons beyond +/-0.5 C.
    phase = pd.Series("neutral", index=d.index, name="phase")
    for label, hit in (("el_nino", d >= 0.5), ("la_nina", d <= -0.5)):
        run = (hit != hit.shift()).cumsum()
        phase[hit & (hit.groupby(run).transform("size") >= 5)] = label
    return pd.concat([d, phase], axis=1)


if __name__ == "__main__":
    e = oni().loc[xm_api.START:xm_api.END]
    e.rename_axis("month").to_csv(xm_api.CLEAN / "enso_monthly.csv")
    h = pd.read_csv(xm_api.CLEAN / "hydro_daily.csv", parse_dates=["date"]).set_index("date")
    m = h[["inflow_mwh", "inflow_hist_mean_mwh", "fill_fraction"]].resample("MS").mean().join(e)
    g = m.groupby("phase")[["inflow_mwh", "inflow_hist_mean_mwh", "fill_fraction"]].mean()
    g["inflow_share_of_mean"] = g.inflow_mwh / g.inflow_hist_mean_mwh
    print(m.phase.value_counts().to_dict())
    print(g.round(2).to_string())
    share = m.inflow_mwh / m.inflow_hist_mean_mwh
    print("correlation of ONI with inflow share, by lag in months",
          {k: round(share.corr(m.oni.shift(k)), 2) for k in range(0, 7)})
    print(e.groupby([(e.phase != e.phase.shift()).cumsum(), "phase"]).apply(
        lambda x: f"{x.index[0]:%Y-%m}..{x.index[-1]:%Y-%m}").to_string())
