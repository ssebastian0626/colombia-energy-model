"""Download ERA5 hourly fields for a box around Colombia from the NSF NCAR archive on AWS (CC BY 4.0).

Only the chunks covering the box are read. One .npz per source file in data/raw/era5/ (reruns skip them).
"""
import re
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import fsspec
import h5py
import numpy as np
import pandas as pd
import requests

BASE = "https://nsf-ncar-era5.s3.amazonaws.com"
OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "era5"
NORTH, SOUTH, WEST, EAST = 13.0, -4.25, 281.0, 293.25  # degrees, longitude 0-360
LAT = slice(int((90 - NORTH) * 4), int((90 - SOUTH) * 4) + 1)
LON = slice(int(WEST * 4), int(EAST * 4) + 1)
INSTANT = {"228_246_100u": "u100", "228_247_100v": "v100", "128_167_2t": "t2m"}


def keys(prefix):
    xml = requests.get(f"{BASE}/?list-type=2&prefix={prefix}", timeout=120).text
    return re.findall(r"<Key>([^<]+)</Key>", xml)


def wanted():
    """(key, name) pairs covering 2021-01-01 05 UTC to 2026-01-01 05 UTC."""
    out = []
    for month in pd.date_range("2021-01-01", "2026-01-01", freq="MS").strftime("%Y%m"):
        for k in keys(f"e5.oper.an.sfc/{month}/"):
            out += [(k, n) for code, n in INSTANT.items() if code in k]
    for month in pd.date_range("2020-12-01", "2025-12-01", freq="MS").strftime("%Y%m"):
        for k in keys(f"e5.oper.fc.sfc.accumu/{month}/"):
            if "128_169_ssrd" in k:
                out.append((k, "ssrd"))
    return out


def one(key, name):
    start = re.search(r"\.(\d{10})_", key).group(1)
    path = OUT / f"{name}_{start}.npz"
    if path.exists():
        return
    for attempt in range(4):
        try:
            with fsspec.open(f"{BASE}/{key}", block_size=2**22, cache_type="bytes") as f, h5py.File(f) as h:
                var = next(d for d in h.values() if d.ndim >= 3)
                data = var[..., LAT, LON]
                lat, lon = h["latitude"][LAT], h["longitude"][LON]
                if name == "ssrd":
                    init = h["forecast_initial_time"][:]
                    hours = (init[:, None] + h["forecast_hour"][:][None, :]).ravel()
                    data = data.reshape(len(hours), *data.shape[2:])
                    units = h["forecast_initial_time"].attrs["units"]
                else:
                    hours, units = h["time"][:], h["time"].attrs["units"]
            units = units.decode() if isinstance(units, bytes) else str(units)
            origin = pd.Timestamp(units.split("since ")[1])
            time = (origin + pd.to_timedelta(hours, unit="h")).values
            tmp = path.with_suffix(".tmp.npz")
            np.savez_compressed(tmp, data=data.astype("float32"), time=time, lat=lat, lon=lon)
            tmp.rename(path)
            return
        except Exception:
            if attempt == 3:
                raise


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = wanted()
    print(len(jobs), "files", flush=True)
    with ProcessPoolExecutor(8) as pool:
        futures = {pool.submit(one, *j): j for j in jobs}
        for n, fut in enumerate(as_completed(futures), 1):
            if fut.exception():
                print("FAIL", futures[fut][0], fut.exception(), flush=True)
            if n % 25 == 0:
                print(n, "done", flush=True)
