"""Phase 2, step 1: one-node hourly dispatch of one year in PyPSA.

Optimised: dispatched hydro (one aggregate reservoir) and dispatched thermal plants.
Fixed at observed values: everything not centrally dispatched, plus all solar and wind.
Thermal cost = the plant's daily offer price to XM; availability = its declared availability.

Inflow cases
  physical : XM inflows minus non-dispatched hydro generation (spill allowed)
  implied  : observed dispatched hydro generation plus storage change (calibrated)
"""
import sys
from functools import lru_cache
from pathlib import Path

import pandas as pd
import pypsa

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import xm_api  # noqa: E402
from clean_generation import FUELS, plant_register  # noqa: E402

RESULTS = xm_api.ROOT / "data" / "results"
SHED_COST = 1e7  # COP/MWh, cost of unserved energy


@lru_cache
def inputs():
    reg = plant_register()
    tech = reg["EnerSource"].map(FUELS)

    def plant_hours(metric):
        d = xm_api.hourly(metric, "Recurso")[["timestamp_local", "code", "value"]]
        return d.dropna(subset=["value"])

    gen = plant_hours("Gene")
    offers = plant_hours("PrecOferDesp").pivot(index="timestamp_local", columns="code", values="value") * 1000
    avail = plant_hours("DispoDeclarada").pivot(index="timestamp_local", columns="code", values="value") / 1000
    hydro_daily = pd.read_csv(xm_api.CLEAN / "hydro_daily.csv", parse_dates=["date"], index_col="date")
    spot = pd.read_csv(xm_api.CLEAN / "price_hourly.csv", parse_dates=["timestamp_local"],
                       index_col="timestamp_local")["price_cop_per_mwh"]
    return tech, gen, offers, avail, hydro_daily, spot


def year_data(year):
    tech, gen, offers, avail, hydro_daily, spot = inputs()
    hours = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:00", freq="h")
    offered = offers.reindex(hours).dropna(axis=1, how="all").columns
    hydro = [c for c in offered if tech.get(c) == "hydro"]
    thermal = [c for c in offered if tech.get(c) in ("gas", "coal", "oil", "biomass")]

    g = gen[gen["timestamp_local"].dt.year == year]
    g = g.pivot(index="timestamp_local", columns="code", values="value").reindex(hours).fillna(0) / 1000
    observed_hydro = g.reindex(columns=hydro, fill_value=0).sum(axis=1)
    observed_thermal = g.reindex(columns=thermal, fill_value=0)
    fixed_hydro = g[[c for c in g.columns if tech.get(c) == "hydro" and c not in hydro]].sum(axis=1)

    cost = offers.reindex(index=hours, columns=thermal)
    available = avail.reindex(index=hours, columns=thermal).fillna(0)
    filled = int((cost.isna() & (available > 0)).sum().sum())  # carry the last offer forward
    cost = cost.ffill().bfill()

    h = hydro_daily.loc[str(year)]
    return {
        "hours": hours, "thermal": thermal, "cost": cost, "available": available, "filled_offers": filled,
        "residual_load": observed_hydro + observed_thermal.sum(axis=1),
        "hydro_available": avail.reindex(index=hours, columns=hydro).fillna(0).sum(axis=1),
        "observed_hydro": observed_hydro, "observed_thermal": observed_thermal, "fixed_hydro": fixed_hydro,
        "daily": h, "tech": tech, "spot": spot.reindex(hours),
    }


def inflow_series(d, case):
    """Hourly inflow to the aggregate reservoir, MW."""
    daily = d["daily"]
    if case == "physical":
        inflow = daily["inflow_mwh"] - d["fixed_hydro"].resample("D").sum()
    else:
        stored = daily["useful_volume_mwh"]
        change = stored.diff().fillna(0)
        inflow = d["observed_hydro"].resample("D").sum() + change
    # spread evenly within the day; a negative day (storage accounting) is set to zero
    return (inflow.clip(lower=0) / 24).reindex(d["hours"], method="ffill")


def solve(year, case):
    d = year_data(year)
    n = pypsa.Network()
    n.set_snapshots(d["hours"])
    n.add("Bus", "colombia")
    n.add("Load", "residual", bus="colombia", p_set=d["residual_load"])
    for code in d["thermal"]:
        p_nom = max(d["available"][code].max(), 1e-3)
        n.add("Generator", code, bus="colombia", carrier=d["tech"][code], p_nom=p_nom,
              p_max_pu=d["available"][code] / p_nom, marginal_cost=d["cost"][code])
    n.add("Generator", "shedding", bus="colombia", p_nom=2e4, marginal_cost=SHED_COST)

    daily = d["daily"]
    capacity = daily["useful_capacity_mwh"].mean()
    p_nom = d["hydro_available"].max()
    target = pd.Series(float("nan"), index=d["hours"])
    target.iloc[-1] = min(daily["useful_volume_mwh"].iloc[-1], capacity)  # end where reality ended
    n.add("StorageUnit", "hydro", bus="colombia", p_nom=p_nom, p_min_pu=0,
          p_max_pu=d["hydro_available"] / p_nom, max_hours=capacity / p_nom,
          state_of_charge_initial=min(daily["useful_volume_mwh"].iloc[0], capacity),
          state_of_charge_set=target, inflow=inflow_series(d, case), marginal_cost=0)

    status, condition = n.optimize(solver_name="highs", solver_options={"output_flag": False})
    assert status == "ok", f"{year} {case}: {status} {condition}"

    out = pd.DataFrame({
        "model_hydro_mw": n.storage_units_t.p_dispatch["hydro"],
        "model_thermal_mw": n.generators_t.p[d["thermal"]].sum(axis=1),
        "model_shed_mw": n.generators_t.p["shedding"],
        "model_spill_mw": n.storage_units_t.spill["hydro"],
        "model_storage_mwh": n.storage_units_t.state_of_charge["hydro"],
        "model_price_cop_mwh": n.buses_t.marginal_price["colombia"],
        "observed_hydro_mw": d["observed_hydro"],
        "observed_thermal_mw": d["observed_thermal"].sum(axis=1),
        "observed_price_cop_mwh": d["spot"],
    })
    out.index.name = "timestamp_local"
    return out, d


def summary(year, case, out, d):
    daily = out.resample("D").mean()
    obs_storage = d["daily"]["useful_volume_mwh"]
    return {
        "year": year, "case": case,
        "hydro_obs_twh": out.observed_hydro_mw.sum() / 1e6, "hydro_model_twh": out.model_hydro_mw.sum() / 1e6,
        "thermal_obs_twh": out.observed_thermal_mw.sum() / 1e6, "thermal_model_twh": out.model_thermal_mw.sum() / 1e6,
        "spill_twh": out.model_spill_mw.sum() / 1e6, "shed_gwh": out.model_shed_mw.sum() / 1e3,
        "price_obs": out.observed_price_cop_mwh.mean() / 1000, "price_model": out.model_price_cop_mwh.mean() / 1000,
        "thermal_daily_corr": daily.observed_thermal_mw.corr(daily.model_thermal_mw),
        "price_daily_corr": daily.observed_price_cop_mwh.corr(daily.model_price_cop_mwh),
        "min_storage_model": out.model_storage_mwh.min() / d["daily"]["useful_capacity_mwh"].mean(),
        "min_storage_obs": (obs_storage / d["daily"]["useful_capacity_mwh"]).min(),
        "filled_offer_hours": d["filled_offers"],
    }


if __name__ == "__main__":
    RESULTS.mkdir(parents=True, exist_ok=True)
    years = [int(a) for a in sys.argv[1:]] or [2021, 2022, 2023, 2024, 2025]
    rows = []
    for year in years:
        for case in ("physical", "implied"):
            out, d = solve(year, case)
            out.round(2).to_csv(RESULTS / f"one_node_{year}_{case}.csv")
            rows.append(summary(year, case, out, d))
    table = pd.DataFrame(rows)
    table.to_csv(RESULTS / "one_node_summary.csv", index=False)
    print(table.round(2).T.to_string())
