"""T06: hourly demand by XM commercialisation market (MW), regulated + unregulated users."""
import xm_api


def build():
    d = xm_api.hourly("DemaCome", "MercadoComercializacion")
    wide = d.groupby(["timestamp_local", "code"])["value"].sum(min_count=1).unstack() / 1000
    return wide.reindex(xm_api.full_hours()).rename_axis("timestamp_local")


if __name__ == "__main__":
    wide = build()
    national = xm_api.hourly("DemaCome", "Sistema").set_index("timestamp_local")["value"] / 1000
    ratio = wide.sum(axis=1, min_count=1) / national.reindex(wide.index)
    xm_api.add_utc(wide.round(3).reset_index()).to_csv(xm_api.CLEAN / "demand_regional_hourly.csv", index=False)
    print("markets", wide.shape[1])
    print("sum of markets / national:", ratio.describe().round(4).to_dict())
    missing = wide.isna().sum()
    print("missing hours per market:", missing[missing > 0].to_dict())
    print("share of demand:", (wide.sum() / wide.sum().sum()).sort_values(ascending=False).round(3).head(10).to_dict())
