"""T13: write notebooks/quality_check.ipynb (plots of every clean dataset, gaps and flags)."""
import nbformat as nbf

import xm_api

CELLS = [
    ("md", "# Quality check of the clean datasets\nBuild the data first (see README). Fill methods and known issues: `data/SOURCES.md`."),
    ("code", """from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

CLEAN = Path('../data/clean')
plt.rcParams.update({'figure.figsize': (11, 3.5), 'axes.grid': True, 'grid.alpha': 0.3})

def load(name, index='timestamp_local'):
    return pd.read_csv(CLEAN / name, parse_dates=[index]).set_index(index)"""),
    ("md", "## Completeness"),
    ("code", """rows = []
for path in sorted(CLEAN.glob('*.csv')):
    d = pd.read_csv(path)
    time = next((c for c in ('timestamp_local', 'date', 'month') if c in d.columns), None)
    keys = [time, 'name'] if time and 'name' in d.columns else time
    rows.append({'file': path.name, 'rows': len(d), 'empty_values': int(d.drop(columns='flag', errors='ignore').isna().sum().sum()),
                 'duplicate_keys': int(d.duplicated(keys).sum()) if time else None,
                 'flagged_rows': int(d['flag'].notna().sum()) if 'flag' in d.columns else 0})
pd.DataFrame(rows)"""),
    ("md", "## Demand (MW)"),
    ("code", """d = load('demand_hourly.csv')
ax = d.demand_mw.resample('D').mean().plot(title='Daily mean demand, MW'); plt.show()
d.demand_mw.groupby([d.index.year, d.index.hour]).mean().unstack(0).plot(title='Average day by year, MW'); plt.show()
u = d[d.flag == 'unusual']
print(len(u), 'unusual hours; days with most:'); print(u.groupby(u.index.date).size().nlargest(10))"""),
    ("md", "## Regional demand"),
    ("code", """r = load('demand_regional_hourly.csv').drop(columns='timestamp_utc')
top = r.mean().nlargest(8)
top.plot.barh(title='Mean demand by market area, MW (top 8)'); plt.show()
r[top.index[:4]].resample('W').mean().plot(title='Weekly mean, MW'); plt.show()
print('missing hours'); print(r.isna().sum()[lambda s: s > 0])"""),
    ("md", "## Generation by technology (MW)"),
    ("code", """g = load('generation_hourly.csv').drop(columns='timestamp_utc')
g.resample('W').mean().plot.area(title='Weekly mean generation, MW', linewidth=0); plt.show()
(g.resample('YS').sum() / 1e6).round(2)"""),
    ("md", "## Capacity factors"),
    ("code", """c = load('capacity_factors_hourly.csv').drop(columns='timestamp_utc')
for kind in ('solar', 'wind'):
    cols = c.filter(like=kind + '_')
    cols.resample('MS').mean().plot(title=f'Monthly mean {kind} capacity factor'); plt.legend(ncol=4, fontsize=8); plt.show()
    cols.groupby(cols.index.hour).mean().plot(title=f'Average day, {kind}'); plt.legend(ncol=4, fontsize=8); plt.show()"""),
    ("md", "## Hydro and El Nino / La Nina"),
    ("code", """h = load('hydro_daily.csv', 'date')
e = load('enso_monthly.csv', 'month')
def shade(ax):
    for m, row in e[e.phase != 'neutral'].iterrows():
        ax.axvspan(m, m + pd.offsets.MonthBegin(), color='orange' if row.phase == 'el_nino' else 'steelblue', alpha=0.15, lw=0)
for col, title in [('inflow_share_of_mean', 'Inflow / historical mean (orange El Nino, blue La Nina)'), ('fill_fraction', 'National reservoir level')]:
    ax = h[col].rolling(30, min_periods=1).mean().plot(title=title); shade(ax); plt.show()
res = pd.read_csv(CLEAN / 'reservoirs_daily.csv')
print('reservoir flags'); print(res[res.flag.notna()].groupby(['name', 'flag']).size())"""),
    ("md", "## Spot price (nominal COP/MWh)"),
    ("code", """p = load('price_hourly.csv').price_cop_per_mwh
ax = p.resample('D').mean().plot(title='Daily mean spot price, COP/MWh', logy=True); shade(ax); plt.show()"""),
    ("md", "## Power plants and grid"),
    ("code", """pl = pd.read_csv(CLEAN / 'power_plants.csv'); subs = pd.read_csv(CLEAN / 'substations.csv'); lines = pd.read_csv(CLEAN / 'lines.csv')
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 7))
for l in lines.itertuples():
    a.plot([l.lon0, l.lon1], [l.lat0, l.lat1], lw=2 if l.voltage_class.startswith('500') else 0.6,
           color={'500': 'red', '230': 'green'}.get(l.voltage_class[:3], 'grey'))
a.scatter(subs.longitude, subs.latitude, s=4, color='black'); a.set_title('Grid: 500 kV red, 220-230 kV green'); a.set_aspect('equal')
for tech, x in pl.dropna(subset=['latitude']).groupby('technology'):
    b.scatter(x.longitude, x.latitude, s=x.capacity_mw.clip(5) / 3, label=tech, alpha=0.6)
b.legend(); b.set_title('Plants with coordinates (size = MW)'); b.set_aspect('equal'); plt.show()
pl.groupby(['technology', pl.flag.fillna('ok')]).capacity_mw.sum().unstack().round(0)"""),
]

if __name__ == "__main__":
    nb = nbf.v4.new_notebook()
    nb.cells = [(nbf.v4.new_markdown_cell if k == "md" else nbf.v4.new_code_cell)(src) for k, src in CELLS]
    nbf.write(nb, xm_api.ROOT / "notebooks" / "quality_check.ipynb")
