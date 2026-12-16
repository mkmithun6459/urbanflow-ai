
import json
from pathlib import Path

import pandas as pd
import h3

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

INPUT_FILE = DATA_DIR / "mandya_h3_aggregated.csv"
OUTPUT_FILE = DATA_DIR / "mandya_h3_mobility.geojson"


def create_geojson():
    df = pd.read_csv(INPUT_FILE)

    features = []

    for _, row in df.iterrows():
        cell = row["h3_index"]

        # H3 boundary returns (latitude, longitude).
        # GeoJSON requires [longitude, latitude].
        boundary = h3.cell_to_boundary(cell)

        coordinates = [
            [longitude, latitude]
            for latitude, longitude in boundary
        ]

        # Close the polygon ring.
        coordinates.append(coordinates[0])

        properties = {
            column: (
                value.item() if hasattr(value, "item") else value
            )
            for column, value in row.items()
        }

        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [coordinates]
            },
            "properties": properties
        }

        features.append(feature)

    geojson = {
        "type": "FeatureCollection",
        "name": "Mandya H3 Mobility Grid",
        "features": features
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(geojson, file, indent=2, allow_nan=False)

    print("=" * 50)
    print("H3 GEOJSON EXPORT COMPLETE")
    print("=" * 50)
    print("Total features:", len(features))
    print("Unique H3 cells:", df["h3_index"].nunique())
    print("Output:", OUTPUT_FILE)
    print("Format: GeoJSON FeatureCollection")

    return geojson


if __name__ == "__main__":
    create_geojson()
