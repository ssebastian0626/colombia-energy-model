"""Plot model against observed for one year: python src/model/plot_one_node.py 2024"""
import sys

import matplotlib.pyplot as plt
import pandas as pd

from one_node import RESULTS

year = int(sys.argv[1]) if len(sys.argv) > 1 else 2024
runs = {c: pd.read_csv(RESULTS / f"one_node_{year}_{c}.csv", parse_dates=[0], index_col=0).resample("D").mean()
        for c in ("physical", "implied")}
obs = runs["implied"]
panels = [("Thermal dispatch, MW", "observed_thermal_mw", "model_thermal_mw"),
          ("Reservoir storage, TWh", None, "model_storage_mwh"),
          ("Spot price, thousand COP/MWh", "observed_price_cop_mwh", "model_price_cop_mwh")]
storage = pd.read_csv(RESULTS.parent / "clean" / "hydro_daily.csv", parse_dates=["date"], index_col="date")

fig, axes = plt.subplots(3, 1, figsize=(10, 8.5), sharex=True)
for ax, (title, o, m) in zip(axes, panels):
    scale = {"model_thermal_mw": 1, "model_storage_mwh": 1e-6, "model_price_cop_mwh": 1e-3}[m]
    real = obs[o] * scale if o else storage.loc[str(year), "useful_volume_mwh"] * scale
    ax.plot(real.index, real, color="black", lw=1.2, label="observed")
    for case, colour in (("physical", "tab:orange"), ("implied", "tab:blue")):
        ax.plot(runs[case].index, runs[case][m] * scale, color=colour, lw=1, label=f"model, {case} inflows")
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.3)
axes[0].legend(fontsize=8)
fig.suptitle(f"One-node dispatch vs observed, {year} (daily means)")
fig.tight_layout()
fig.savefig(RESULTS / f"one_node_{year}.png", dpi=150)
