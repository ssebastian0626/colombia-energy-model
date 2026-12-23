# Phase 2, step 1: one-node dispatch

```bash
python src/model/one_node.py
```

```bash
python src/model/plot_one_node.py 2024
```

Needs the Phase 1 data (`python src/run_all.py`). About 5 minutes for 2021-2025. Results go to `data/results/` (not committed).

## Setup
- One bus, hourly, each year solved on its own (PyPSA + HiGHS).
- Optimised: hydro with offers to XM (one reservoir) and thermal plants (offer price as cost, declared availability as limit).
- Fixed at observed: non-dispatched plants, all solar and wind. The load left to cover equals observed dispatched hydro + thermal.
- Reservoir starts and ends each year at the observed level. Missing offer hours carry the previous offer forward.
- Not included: grid, unit commitment, start-up costs, reserves, minimum reservoir levels, uncertainty.

## Results

| Year | Thermal TWh observed | model, physical | Price observed (thousand COP/MWh) | model, physical | model, implied |
|---|---|---|---|---|---|
| 2021 | 11.6 | 1.5 | 150 | 75 | 220 |
| 2022 | 10.5 | 0.1 | 216 | 4 | 370 |
| 2023 | 17.8 | 6.0 | 558 | 274 | 675 |
| 2024 | 23.6 | 16.0 | 676 | 509 | 645 |
| 2025 | 10.1 | 0.2 | 240 | 15 | 513 |

No unserved demand in any run.

## What this says
- **With physical inflows the model uses far too little thermal.** One reservoir with perfect foresight gets much more out of the water than the real system did: it cannot represent local spill, river constraints or caution about drought.
- **With implied inflows, annual thermal matches by construction**, so it is not a validation. Only the timing is: daily correlation with observed thermal is 0.35 to 0.63.
- **The model price is almost flat within a year**, because it knows all future inflows. It does not reproduce price spikes such as late 2024.
- Offer prices are real market data, so price levels are not an independent check either.

## Next improvements, in order
1. Limited foresight (rolling horizon with a water value) instead of one full-year solve.
2. Minimum reservoir levels and a split into a few reservoirs, with run-of-river separate.
3. Minimum thermal generation for grid security.
