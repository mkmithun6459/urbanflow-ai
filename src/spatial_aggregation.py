
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

GRID_FILE = DATA_DIR / "mandya_h3_grid.csv"
MOBILITY_FILE = DATA_DIR / "mandya_mobility_data.csv"
OUTPUT_FILE = DATA_DIR / "mandya_h3_aggregated.csv"


def aggregate_mobility():
    # Load H3 grid and mobility data
    grid = pd.read_csv(GRID_FILE)
    mobility = pd.read_csv(MOBILITY_FILE)

    # Validate H3 indexes
    if grid["h3_index"].duplicated().any():
        raise ValueError("Duplicate H3 indexes found in grid.")

    # Aggregate metrics in case multiple observations belong
    # to the same H3 cell.
    metrics = mobility.groupby("h3_index", as_index=False).agg(
        crowd_count=("crowd_count", "sum"),
        buses_present=("buses_present", "sum"),
        bus_trips_per_hour=("bus_trips_per_hour", "sum"),
        other_transit_count=("other_transit_count", "sum"),
        transport_count=("transport_count", "sum")
    )

    # Merge metrics with the complete H3 grid
    result = grid.merge(
        metrics,
        on="h3_index",
        how="left"
    )

    # Fill cells without observations
    metric_columns = [
        "crowd_count",
        "buses_present",
        "bus_trips_per_hour",
        "other_transit_count",
        "transport_count"
    ]

    result[metric_columns] = result[metric_columns].fillna(0)

    # Calculate crowd and transport classifications
    result["crowd_level"] = pd.cut(
        result["crowd_count"],
        bins=[-1, 99, 199, 299, float("inf")],
        labels=["Low", "Moderate", "High", "Critical"]
    ).astype(str)

    # Calculate crowd-to-transport ratio
    result["crowd_transport_ratio"] = (
        result["crowd_count"] /
        result["transport_count"].clip(lower=1)
    ).round(2)

    # Export
    result.to_csv(OUTPUT_FILE, index=False)

    print("=" * 50)
    print("H3 SPATIAL AGGREGATION COMPLETE")
    print("=" * 50)
    print("Total H3 cells:", len(result))
    print("Unique H3 cells:", result["h3_index"].nunique())
    print("Total crowd:", result["crowd_count"].sum())
    print("Total buses:", result["buses_present"].sum())
    print("Total transport:", result["transport_count"].sum())
    print("\nCrowd distribution:")
    print(result["crowd_level"].value_counts())
    print("\nOutput:", OUTPUT_FILE)

    return result


if __name__ == "__main__":
    aggregate_mobility()
