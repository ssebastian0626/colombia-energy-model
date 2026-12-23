"""T07: power plant list with technology, capacity, location and commissioning date."""
import re
import unicodedata

import pandas as pd

import paratec
import xm_api
from clean_generation import plant_register

TECH = {"hidráulica": "hydro", "térmica": "thermal", "solar": "solar", "eólica": "wind"}


def norm(name):
    text = unicodedata.normalize("NFKD", str(name).upper()).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Z0-9]", "", text)


def build():
    p = pd.DataFrame(paratec.get("mapas/api/GenerationMap/GenerationMapInfo"))
    t = pd.DataFrame({
        "name": p["elementName"], "technology": p["type"].map(TECH),
        "capacity_mw": p["netEffectiveCapacity"], "latitude": p["lat"], "longitude": p["lng"],
        "department": p["department"], "municipality": p["municipality"], "subarea": p["subArea"],
        "commissioning_date": pd.to_datetime(p["fpoDate"]).dt.date, "state": p["elementStateName"],
        "dispatch": p["operationMode"], "operator": p["operatorCompanyName"],
    })
    fuels = pd.DataFrame(paratec.get("reportegeneracion/api/ThermalPlant/getAllFuel"))
    fuels = fuels.groupby("elementName")["fossilFuelType"].agg(lambda s: "/".join(sorted(set(s.dropna()))))
    t["fuel"] = t["name"].map(fuels)
    reg = plant_register()
    codes = pd.Series(reg.index, index=reg["Name"].map(norm))
    codes = codes[~codes.index.duplicated(keep=False)]  # ambiguous names stay unmatched
    t["xm_code"] = t["name"].map(norm).map(codes)
    flags = {"no_coordinates": t["latitude"].isna() | t["longitude"].isna(),
             "after_study_period": pd.to_datetime(t["commissioning_date"]) > xm_api.END,
             "no_date": t["commissioning_date"].isna(),
             "duplicate_name": t["name"].duplicated(keep=False)}
    t["flag"] = [";".join(k for k, v in flags.items() if v.iloc[i]) for i in range(len(t))]
    return t.sort_values(["technology", "capacity_mw"], ascending=[True, False])


if __name__ == "__main__":
    t = build()
    t.to_csv(xm_api.CLEAN / "power_plants.csv", index=False)
    print(t.groupby("technology").agg(plants=("name", "size"), mw=("capacity_mw", "sum"),
          no_coords=("latitude", lambda s: s.isna().sum()), with_code=("xm_code", "count")).round(0).to_string())
    print("MW in service by 2025-12-31", t[pd.to_datetime(t.commissioning_date) <= xm_api.END].groupby("technology").capacity_mw.sum().round().to_dict())
    print("thermal fuels", t[t.technology == "thermal"].groupby("fuel", dropna=False).capacity_mw.sum().round().to_dict())
    print("flags", t["flag"].value_counts().to_dict())
    cap = xm_api.daily("CapEfecNeta", "Recurso")
    reg = plant_register()
    last = cap[cap.date == xm_api.END]
    print("XM capacity on 2025-12-31 by source",
          last.value.astype(float).div(1000).groupby(last.code.map(reg.EnerSource)).sum().round().to_dict())
