import json
import os
from pathlib import Path

ROOT = Path(r"E:\paper-4\research")
MATRIX = ROOT / "ws_results" / "experiment" / "matrix4"

densities = ["SPARSE", "MEDIUM", "DENSE"]
voids = ["NO_VOID", "SMALL_VOID", "LARGE_VOID"]

results = {}

for d in densities:
    results[d] = {}
    for v in voids:
        dir_path = MATRIX / d / v
        if dir_path.exists():
            vals = []
            for f in dir_path.glob("DGSF_*.json"):
                with open(f, "r") as jf:
                    data = json.load(jf)
                    if "metrics" in data and "fallbackSharePct" in data["metrics"]:
                        vals.append(data["metrics"]["fallbackSharePct"])
            results[d][v] = sum(vals) / len(vals) if vals else 0.0
        else:
            results[d][v] = None

print(json.dumps(results, indent=2))
