"""Cached downloads from XM's Paratec public API (plants and grid). Raw files are never overwritten."""
import json

import requests

import xm_api

BASE = "https://paratecbackend.xm.com.co"
RAW = xm_api.ROOT / "data" / "raw" / "paratec"


def get(path):
    RAW.mkdir(parents=True, exist_ok=True)
    file = RAW / (path.replace("/", "_") + ".json")
    if not file.exists():
        r = requests.get(f"{BASE}/{path}", timeout=180)
        r.raise_for_status()
        file.write_text(r.text)
    return json.loads(file.read_text())["data"]
