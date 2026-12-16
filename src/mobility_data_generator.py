
import pandas as pd
import random
import math

from pathlib import Path
from datetime import datetime, timezone

# ==========================================
# ERROR 404 | MOBILITY DATA GENERATOR
# ==========================================

random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent

GRID_FILE = BASE_DIR / "data" / "mandya_h3_grid.csv"
OUTPUT_FILE = BASE_DIR / "data" / "mandya_mobility_data.csv"

# Load existing H3 cells
df = pd.read_csv(GRID_FILE)

# Study area centre
center_lat = df["latitude"].mean()
center_lon = df["longitude"].mean()

records = []

# ==========================================
# GENERATE SIMULATED MOBILITY DATA
# ==========================================

for _, row in df.iterrows():

    lat = row["latitude"]
    lon = row["longitude"]

    # Distance from study area centre
    distance = math.sqrt(
        (lat - center_lat) ** 2 +
        (lon - center_lon) ** 2
    )

    # Illustrative spatial activity pattern
    activity_factor = max(
        0.2,
        math.exp(-distance * 12)
    )

    # Simulated crowd estimate
    crowd_count = int(
        random.randint(50, 500) * activity_factor
    )

    # Simulated public transportation
    buses_present = random.randint(0, 8)

    bus_trips_per_hour = random.randint(0, 20)

    other_transit_count = random.randint(0, 5)

    transport_count = (
        buses_present + other_transit_count
    )

    # Crowd classification
    if crowd_count < 100:
        crowd_level = "Low"

    elif crowd_count < 200:
        crowd_level = "Moderate"

    elif crowd_count < 300:
        crowd_level = "High"

    else:
        crowd_level = "Critical"

    records.append({

        "h3_index": row["h3_index"],

        "crowd_count": crowd_count,

        "buses_present": buses_present,

        "bus_trips_per_hour": bus_trips_per_hour,

        "other_transit_count": other_transit_count,

        "transport_count": transport_count,

        "crowd_level": crowd_level,

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "data_source": "SIMULATED"

    })

# ==========================================
# SAVE DATASET
# ==========================================

mobility_df = pd.DataFrame(records)

mobility_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("=" * 50)
print("ERROR 404 | MOBILITY DATA GENERATOR")
print("=" * 50)

print("Total H3 cells:", len(mobility_df))

print(
    "Total estimated crowd:",
    mobility_df["crowd_count"].sum()
)

print(
    "Total buses present:",
    mobility_df["buses_present"].sum()
)

print(
    "Total other transit vehicles:",
    mobility_df["other_transit_count"].sum()
)

print("\nCrowd distribution:")
print(mobility_df["crowd_level"].value_counts())

print("\nFirst 5 records:")
print(mobility_df.head().to_string(index=False))

print("\nDataset saved:", OUTPUT_FILE)
print("Data source: SIMULATED")
