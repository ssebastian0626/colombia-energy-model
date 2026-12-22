"""T12: hourly national spot price (precio de bolsa), nominal COP per MWh."""
import xm_api


def build():
    p = xm_api.hourly("PrecBolsNaci", "Sistema").set_index("timestamp_local")["value"] * 1000
    assert not p.index.duplicated().any()
    return p.reindex(xm_api.full_hours()).rename("price_cop_per_mwh").rename_axis("timestamp_local")


if __name__ == "__main__":
    p = build()
    xm_api.add_utc(p.round(2).reset_index()).to_csv(xm_api.CLEAN / "price_hourly.csv", index=False)
    print("hours", len(p), "missing", p.isna().sum(), "<=0", (p <= 0).sum())
    print(p.resample("YS").agg(["min", "mean", "max"]).round(-3).to_string())
