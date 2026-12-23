"""T08: hourly generation by technology (MW), summed from XM's per-plant series."""
import pandas as pd

import xm_api

FUELS = {"AGUA": "hydro", "RAD SOLAR": "solar", "VIENTO": "wind", "GAS": "gas", "CARBON": "coal",
         "ACPM": "oil", "COMBUSTOLEO": "oil", "JET-A1": "oil", "GLP": "oil",
         "BAGAZO": "biomass", "BIOGAS": "biomass", "BIOMASA": "biomass"}
COLUMNS = ["hydro", "gas", "coal", "oil", "biomass", "solar", "wind", "unknown"]


def plant_register():
    items = xm_api.post("lists", {"MetricId": "ListadoRecursos", "Entity": "Sistema"})["Items"]
    reg = pd.DataFrame([i["ListEntities"][0]["Values"] for i in items])
    return reg.drop_duplicates("Code").set_index("Code")


def build():
    g = xm_api.hourly("Gene", "Recurso")
    tech = g["code"].map(plant_register()["EnerSource"].map(FUELS)).fillna("unknown")
    wide = (g["value"] / 1000).groupby([g["timestamp_local"], tech.rename("tech")]).sum().unstack()
    return wide.reindex(index=xm_api.full_hours(), columns=COLUMNS).fillna(0).rename_axis("timestamp_local")


if __name__ == "__main__":
    wide = build()
    system = xm_api.hourly("Gene", "Sistema").set_index("timestamp_local")["value"].reindex(wide.index) / 1000
    diff = (wide.sum(axis=1) - system).abs()
    assert system.notna().all() and diff.max() < 1, f"plant sum differs from system total: {diff.max()}"
    xm_api.add_utc(wide.round(3).reset_index()).to_csv(xm_api.CLEAN / "generation_hourly.csv", index=False)
    print("max |plants - system| MW", diff.max())
    print((wide.resample("YS").sum() / 1e6).round(2).to_string())
