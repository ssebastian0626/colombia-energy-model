"""Rebuild every dataset. Downloads are cached, so reruns only redo the cleaning."""
import subprocess
import sys
from pathlib import Path

STEPS = ["download_xm", "download_era5", "clean_demand", "regional_demand", "clean_generation", "clean_price",
         "clean_hydro", "enso", "capacity_factors", "clean_plants", "clean_network", "make_quality_notebook"]

if __name__ == "__main__":
    for step in STEPS:
        print(f"== {step}", flush=True)
        subprocess.run([sys.executable, str(Path(__file__).parent / f"{step}.py")], check=True)
