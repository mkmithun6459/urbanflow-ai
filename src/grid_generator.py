
import h3
import pandas as pd
from pathlib import Path

# ==========================================
# ERROR 404 - MANDYA GEOSPATIAL ENGINE
# ==========================================

RESOLUTION = 8

# Approximate pilot study boundary.
# This is NOT the official Mandya municipal boundary.

MANDYA_BOUNDARY = [
    (12.490, 76.860),
    (12.550, 76.860),
    (12.550, 76.930),
    (12.490, 76.930),
    (12.490, 76.860)
]


def generate_mandya_grid():

    polygon = h3.LatLngPoly(MANDYA_BOUNDARY)

    cells = h3.polygon_to_cells(
        polygon,
        RESOLUTION
    )

    records = []

    for cell in cells:

        latitude, longitude = h3.cell_to_latlng(cell)

        boundary = h3.cell_to_boundary(cell)

        records.append({
            "h3_index": cell,
            "resolution": h3.get_resolution(cell),
            "latitude": latitude,
            "longitude": longitude,
            "area_km2": h3.cell_area(
                cell,
                unit="km^2"
            ),
            "boundary": str(boundary)
        })

    return pd.DataFrame(records)


def main():

    df = generate_mandya_grid()

    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "mandya_h3_grid.csv"

    df.to_csv(output_file, index=False)

    print("\n===== ERROR 404 GEOSPATIAL ENGINE =====")

    print("H3 Resolution:", RESOLUTION)
    print("Total H3 Cells:", len(df))

    print("\nFirst 5 cells:")
    print(df.head())

    print(
        "\nTotal cell area:",
        round(df["area_km2"].sum(), 3),
        "km²"
    )

    print("\nCSV saved:", output_file.resolve())


if __name__ == "__main__":
    main()
