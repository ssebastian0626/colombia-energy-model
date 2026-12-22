"""T05: hourly national demand (MW). Nothing is filled or altered; problems are flagged."""
import pandas as pd

import xm_api

THRESHOLD = 0.15  # flag hours this far from the typical same weekday-hour


def series(metric):
    d = xm_api.hourly(metric, "Sistema").set_index("timestamp_local")["value"] / 1000  # kWh in 1 h -> MW
    assert not d.index.duplicated().any(), f"duplicate hours in {metric}"
    return d.reindex(xm_api.full_hours())


def build():
    t = pd.DataFrame({
        "served_mw": series("DemaCome"),
        "export_mw": series("ExpoEner").fillna(0),  # XM omits days with no exchange
        "import_mw": series("ImpoEner").fillna(0),
        "demand_real_mw": series("DemaReal"),
    })
    t["demand_mw"] = t["served_mw"] - t["export_mw"]
    slot = t.index.dayofweek * 24 + t.index.hour
    typical = t["demand_mw"].groupby(slot).transform(lambda s: s.rolling(9, center=True, min_periods=5).median())
    t["deviation"] = t["demand_mw"] / typical - 1
    t["flag"] = ""
    t.loc[t["demand_mw"].isna(), "flag"] = "missing"
    t.loc[t["deviation"].abs() > THRESHOLD, "flag"] = "unusual"
    return t


def check_against_daily(t):
    """Daily sum must match XM's own system demand (DemaSIN)."""
    ref = xm_api.daily("DemaSIN", "Sistema").set_index("date")["value"].astype(float) / 1000
    ref.index = pd.to_datetime(ref.index)
    return t["demand_mw"].resample("D").sum(min_count=24) / ref - 1


if __name__ == "__main__":
    t = build()
    err = check_against_daily(t)
    cols = ["demand_mw", "demand_real_mw", "export_mw", "import_mw", "flag"]
    out = t[cols].round(3).rename_axis("timestamp_local").reset_index()
    xm_api.add_utc(out).to_csv(xm_api.CLEAN / "demand_hourly.csv", index=False)
    print("hours", len(t), "missing", t["demand_mw"].isna().sum(), "unusual", (t["flag"] == "unusual").sum())
    print("range MW", t["demand_mw"].min().round(), t["demand_mw"].max().round())
    print("annual TWh", (t["demand_mw"].resample("YS").sum() / 1e6).round(2).tolist())
    print("daily vs DemaSIN: mean abs", err.abs().mean().round(5), "max", err.abs().max().round(4),
          "days >1%", int((err.abs() > 0.01).sum()))
    u = t[t["flag"] == "unusual"]
    print(u.groupby(u.index.date)["deviation"].agg(["count", "mean"]).sort_values("count", ascending=False).head(20))
