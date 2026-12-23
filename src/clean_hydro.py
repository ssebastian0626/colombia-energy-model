"""T10: daily hydro inflows and reservoir storage, in energy units (MWh)."""
import pandas as pd

import xm_api


def system(metric):
    d = xm_api.daily(metric, "Sistema")
    s = pd.Series(d["value"].astype(float).values / 1000, index=pd.to_datetime(d["date"]))
    assert not s.index.duplicated().any(), f"duplicate days in {metric}"
    return s.reindex(pd.date_range(xm_api.START, xm_api.END, freq="D"))


def reservoirs():
    def one(metric):
        d = xm_api.daily(metric, "Embalse")
        return d.set_index(["date", "name"])["value"].astype(float) / 1000

    r = pd.concat({"useful_volume_mwh": one("VoluUtilDiarEner"), "useful_capacity_mwh": one("CapaUtilDiarEner")}, axis=1)
    r["fill_fraction"] = r["useful_volume_mwh"] / r["useful_capacity_mwh"]
    r["flag"] = ""
    r.loc[(r["fill_fraction"] > 1) | (r["fill_fraction"] < 0), "flag"] = "outside_0_1"
    r.loc[r[["useful_volume_mwh", "useful_capacity_mwh"]].isna().any(axis=1), "flag"] = "missing"
    return r.sort_index()


def national():
    t = pd.DataFrame({
        "inflow_mwh": system("AporEner"),
        "inflow_hist_mean_mwh": system("AporEnerMediHist"),
        "useful_volume_mwh": system("VoluUtilDiarEner"),
        "useful_capacity_mwh": system("CapaUtilDiarEner"),
    })
    t["inflow_share_of_mean"] = t["inflow_mwh"] / t["inflow_hist_mean_mwh"]
    t["fill_fraction"] = t["useful_volume_mwh"] / t["useful_capacity_mwh"]
    return t.rename_axis("date")


if __name__ == "__main__":
    t, r = national(), reservoirs()
    t.round(4).to_csv(xm_api.CLEAN / "hydro_daily.csv")
    r.round(4).to_csv(xm_api.CLEAN / "reservoirs_daily.csv")
    print("days", len(t), "missing", t.isna().sum().to_dict())
    print(t.resample("YS").mean().round(3).to_string())
    print("reservoirs", r.index.get_level_values("name").nunique(), "flags", r["flag"].value_counts().to_dict())
    print(r[r["flag"] != ""].groupby(["name", "flag"]).size())
