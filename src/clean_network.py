"""T11: transmission substations and lines (endpoints, voltage, length, ratings)."""
import pandas as pd

import paratec
import xm_api


def substations():
    s = pd.DataFrame(paratec.get("mapas/api/TransmissionMap/getMarkers"))
    return s.rename(columns={"elementName": "name", "operatorCompanyName": "operator", "subArea": "subarea"})[
        ["name", "voltages", "latitude", "longitude", "department", "subarea", "operator", "fpoDate"]]


def lines():
    rows = []
    for f in paratec.get("mapas/api/TransmissionMap/getLines"):
        p, (a, b) = f["properties"], f["geometry"]["coordinates"]
        rows.append({"name": p["nameLine"], "bus0": p["sub1"], "bus1": p["sub2"], "voltage_class": p["energy"],
                     "length_km": p.get("longitude"),  # Paratec's "longitude" is the line length (longitud)
                     "rated_current_a": p.get("ratedCurrent"), "emergency_current_a": p.get("emergencyLimit"),
                     "lon0": a[0], "lat0": a[1], "lon1": b[0], "lat1": b[1], "operator": p["operator"]})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    s, l = substations(), lines()
    l["flag"] = ""
    l.loc[~(l.bus0.isin(s.name) & l.bus1.isin(s.name)), "flag"] = "endpoint_not_in_substations"
    l.loc[l.length_km.isna() | (l.length_km <= 0), "flag"] = "no_length"
    l.loc[l.rated_current_a.isna() | (l.rated_current_a <= 0), "flag"] = "no_rating"
    s.to_csv(xm_api.CLEAN / "substations.csv", index=False)
    l.to_csv(xm_api.CLEAN / "lines.csv", index=False)
    print("substations", len(s), "duplicate names", s.name.duplicated().sum(), "lines", len(l))
    print(l.voltage_class.value_counts().to_dict(), l["flag"].value_counts().to_dict())
    print(l[["length_km", "rated_current_a"]].describe().round(1).to_string())
    # connectivity
    parent = {}
    def root(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in zip(l.bus0, l.bus1):
        parent[root(a)] = root(b)
    sizes = pd.Series([root(n) for n in set(l.bus0) | set(l.bus1)]).value_counts()
    print("buses in lines", sizes.sum(), "components", len(sizes), "largest", sizes.head(4).tolist())
