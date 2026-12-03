import random
import pandas as pd

# Approximate demo area around Dehradun; coordinates are synthetic and for demonstration only.
DEPOT_LAT = 30.3250
DEPOT_LON = 78.0410

def generate_bins(count: int = 18, seed: int = 42) -> pd.DataFrame:
    """Create repeatable simulated smart-bin readings around the demo depot."""
    rng = random.Random(seed)
    rows = []
    for i in range(1, count + 1):
        rows.append({
            "bin_id": f"BIN-{i:03d}",
            "fill_level": rng.randint(10, 100),
            "latitude": round(DEPOT_LAT + rng.uniform(-0.025, 0.025), 6),
            "longitude": round(DEPOT_LON + rng.uniform(-0.025, 0.025), 6),
        })
    return pd.DataFrame(rows)
