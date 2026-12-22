"""Shared helpers for the XM API. Raw monthly responses are cached and never overwritten."""
import gzip
import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "xm"
CLEAN = ROOT / "data" / "clean"
BASE = "https://servapibi.xm.com.co"
START, END = "2021-01-01", "2025-12-31"


def post(endpoint, body, tries=5):
    for attempt in range(tries):
        try:
            r = requests.post(f"{BASE}/{endpoint}", json=body, timeout=120)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError):
            if attempt == tries - 1:
                raise
            time.sleep(5 * 2**attempt)


def months(start=START, end=END):
    for first in pd.date_range(start, end, freq="MS"):
        yield first.strftime("%Y-%m-%d"), (first + pd.offsets.MonthEnd()).strftime("%Y-%m-%d")


def fetch(endpoint, metric, entity, start=START, end=END):
    """Return the list of 'Items' for all months, downloading only what is not cached."""
    folder = RAW / f"{metric}_{entity}"
    folder.mkdir(parents=True, exist_ok=True)
    items = []
    for first, last in months(start, end):
        path = folder / f"{first[:7]}.json.gz"
        if not path.exists():
            body = {"MetricId": metric, "StartDate": first, "EndDate": last, "Entity": entity}
            data = post(endpoint, body)
            with gzip.open(path, "wt") as f:
                json.dump(data, f)
        with gzip.open(path, "rt") as f:
            items += json.load(f).get("Items", [])
    return items


def hourly(metric, entity):
    """Long table: date, hour start (local), id, code, value. XM Hour01 is 00:00-01:00."""
    rows = []
    for day in fetch("hourly", metric, entity):
        for ent in day.get("HourlyEntities", []):
            v = ent["Values"]
            code = v.get("code") or v.get("Code")
            for h in range(1, 25):
                raw = v.get(f"Hour{h:02d}")
                rows.append((day["Date"], h - 1, ent["Id"], code, raw))
    df = pd.DataFrame(rows, columns=["date", "hour", "id", "code", "value"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df["timestamp_local"] = pd.to_datetime(df["date"]) + pd.to_timedelta(df["hour"], unit="h")
    return df


def daily(metric, entity):
    rows = []
    for day in fetch("daily", metric, entity):
        for ent in day.get("DailyEntities", []):
            rows.append({"date": day["Date"], "id": ent["Id"], **{k.lower(): v for k, v in ent.items() if k != "Id"}})
    return pd.DataFrame(rows)


def full_hours():
    return pd.date_range(START, f"{END} 23:00", freq="h")


def add_utc(df):
    """Insert the UTC timestamp next to the local one (Colombia is UTC-5 all year)."""
    df.insert(1, "timestamp_utc", df["timestamp_local"] + pd.Timedelta(hours=5))
    return df
