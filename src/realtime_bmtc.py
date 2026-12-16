
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
import folium
import h3
from folium.plugins import MarkerCluster

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "data" / "bmtc_realtime_map.html"

FEED_URL = "https://maps.reclaim.city/bengaluru/live/vehicles.json"
POLL_SECONDS = 15
MAX_FIX_AGE_SECONDS = 180
H3_RESOLUTION = 8


def fetch_vehicles():
    response = requests.get(FEED_URL, timeout=15)
    response.raise_for_status()
    payload = response.json()

    vehicles = []
    now = time.time()

    for row in payload.get("v", []):
        try:
            vehicle_id = str(row[0])
            route = str(row[1])
            lat = float(row[2])
            lon = float(row[3])
            bearing = float(row[4])
            fix_time = int(row[5])
            flags = str(row[6]) if len(row) > 6 else ""

            age = now - fix_time

            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                continue

            if age < -60 or age > MAX_FIX_AGE_SECONDS:
                continue

            vehicles.append({
                "id": vehicle_id,
                "route": route,
                "lat": lat,
                "lon": lon,
                "bearing": bearing,
                "fix_time": fix_time,
                "age": int(age),
                "flags": flags,
                "cell": h3.latlng_to_cell(
                    lat, lon, H3_RESOLUTION
                )
            })
        except (ValueError, TypeError, IndexError):
            continue

    return vehicles, payload.get("t")


def build_map(vehicles, feed_timestamp):
    if not vehicles:
        raise RuntimeError("No fresh vehicle positions found.")

    center_lat = sum(v["lat"] for v in vehicles) / len(vehicles)
    center_lon = sum(v["lon"] for v in vehicles) / len(vehicles)

    m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=12,
    tiles=None
)

    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles © Esri",
        name="Esri Street Map",
        overlay=False,
        control=True
    ).add_to(m)

    
    # Count live buses in each H3 cell
    cell_counts = {}

    for vehicle in vehicles:
        cell = vehicle["cell"]
        cell_counts[cell] = cell_counts.get(cell, 0) + 1

    # Build a surrounding coverage grid
    # Includes neighboring cells with zero observed buses
    coverage_cells = set()

    for cell in cell_counts:
        coverage_cells.update(h3.grid_disk(cell, 1))

    # Identify cells with no currently observed buses
    gap_cells = [
        cell for cell in coverage_cells
        if cell_counts.get(cell, 0) == 0
    ]

    # Draw active H3 cells
    
# Draw H3 mobility coverage
    for cell in coverage_cells:
        count = cell_counts.get(cell, 0)
        boundary = h3.cell_to_boundary(cell)

        if count == 0:
            color = "#64748b"  # No bus observed
            status = "No bus observed"
        elif count <= 2:
            color = "#22c55e"
            status = "Low bus presence"
        elif count <= 5:
            color = "#f97316"
            status = "Moderate bus presence"
        else:
            color = "#dc2626"
            status = "High bus concentration"

        folium.Polygon(
            locations=list(boundary),
            color=color,
            weight=1.5,
            fill=True,
            fill_color=color,
            fill_opacity=0.42,
            tooltip=(
                f"H3: {cell} | Buses: {count} | "
                f"Status: {status}"
            )
        ).add_to(m)


    # Add vehicle markers
    cluster = MarkerCluster(name="Live BMTC buses").add_to(m)

    for v in vehicles:
        popup = f"""
        <b>BMTC Vehicle</b><br>
        Vehicle ID: {v['id']}<br>
        Route: {v['route']}<br>
        H3 Cell: {v['cell']}<br>
        Bearing: {v['bearing']}°<br>
        GPS fix age: {v['age']} seconds<br>
        Flags: {v['flags']}
        """

        folium.Marker(
            location=[v["lat"], v["lon"]],
            tooltip=f"Bus {v['id']} | Route {v['route']}",
            popup=folium.Popup(popup, max_width=300),
            icon=folium.Icon(
                color="blue",
                icon="bus",
                prefix="fa"
            )
        ).add_to(cluster)

    updated = datetime.now().strftime("%H:%M:%S")

    panel = f"""
    <div style="
        position:fixed;top:15px;left:55px;z-index:9999;
        background:white;padding:14px;border-radius:10px;
        box-shadow:0 2px 10px #777;font-family:Arial;
        min-width:220px;">
        <b>Fresh vehicle records:</b> {len(vehicles)}<br>
        <b>Unique buses:</b> {len(set(v['id'] for v in vehicles))}<br>
        <b>Active H3 cells:</b> {len(cell_counts)}<br>
        <b>Coverage cells:</b> {len(coverage_cells)}<br>
        <b>No-bus cells:</b> {len(gap_cells)}<br>
        <b>H3 resolution:</b> {H3_RESOLUTION}<br>
        <b>Last update:</b> {updated}<br>
        <small>GPS fixes older than 180 seconds excluded.</small>
    </div>
    """

    m.get_root().html.add_child(folium.Element(panel))

    # Reload map periodically to show refreshed data
    m.get_root().header.add_child(
        folium.Element('<meta http-equiv="refresh" content="15">')
    )

    folium.LayerControl().add_to(m)
    m.save(OUTPUT)


def main():
    print("Starting UrbanFlow AI live BMTC integration...")
    print("Press CTRL+C to stop.")

    while True:
        try:
            vehicles, timestamp = fetch_vehicles()
            build_map(vehicles, timestamp)

            print(
                f"[{datetime.now():%H:%M:%S}] "
                f"{len(vehicles)} fresh buses | "
                f"Map: {OUTPUT}"
            )

        except Exception as error:
            print(f"Feed/update error: {error}")

        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
