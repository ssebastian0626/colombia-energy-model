# colombia-energy-model
This is an energy lab i decided to  start on my own. I want to test open source models on the colombian landscape and find out possible scenarios for the country 

## Phase 1: data (2021-2025, hourly)

Rebuild all datasets (first run downloads about 1.3 GB and takes around 45 minutes):

```bash
pip install -r requirements.txt
```

```bash
python src/run_all.py
```

Then open `notebooks/quality_check.ipynb`.

- What each dataset is, its source, licence and known issues: `data/SOURCES.md`
- Why things were done this way: `DECISIONS.md`
- Status and next steps: `TASKS.md`

XM data is not committed to this repository because XM's terms do not allow redistribution.
