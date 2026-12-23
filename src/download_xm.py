"""Download every XM metric the project uses (cached, safe to rerun)."""
from concurrent.futures import ThreadPoolExecutor

import xm_api

METRICS = [
    ("hourly", "DemaReal", "Sistema"), ("hourly", "DemaCome", "Sistema"),
    ("hourly", "DemaCome", "MercadoComercializacion"), ("hourly", "Gene", "Sistema"),
    ("hourly", "Gene", "Recurso"), ("hourly", "PrecOferDesp", "Recurso"), ("hourly", "DispoDeclarada", "Recurso"),
    ("hourly", "PrecBolsNaci", "Sistema"),
    ("hourly", "ImpoEner", "Sistema"), ("hourly", "ExpoEner", "Sistema"),
    ("daily", "DemaSIN", "Sistema"), ("daily", "AporEner", "Sistema"),
    ("daily", "AporEnerMediHist", "Sistema"), ("daily", "VoluUtilDiarEner", "Sistema"),
    ("daily", "CapaUtilDiarEner", "Sistema"), ("daily", "VoluUtilDiarEner", "Embalse"),
    ("daily", "CapaUtilDiarEner", "Embalse"), ("daily", "CapEfecNeta", "Recurso"),
]


def one(spec):
    try:
        items = xm_api.fetch(*spec)
        return f"ok   {spec[1]}_{spec[2]}: {len(items)} days"
    except Exception as err:  # report and carry on with the other metrics
        return f"FAIL {spec[1]}_{spec[2]}: {err}"


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        print("\n".join(pool.map(one, METRICS)))
