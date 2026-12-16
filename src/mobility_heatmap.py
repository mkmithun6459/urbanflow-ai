
import json
from pathlib import Path

import folium
from folium.features import GeoJsonPopup, GeoJsonTooltip

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "data" / "mandya_h3_mobility.geojson"
OUTPUT = ROOT / "data" / "urbanflow_mobility_heatmap.html"

with open(INPUT, encoding="utf-8") as f:
    geojson = json.load(f)

features = geojson["features"]

def color_for(value, breaks, colors):
    for limit, color in zip(breaks, colors):
        if value <= limit:
            return color
    return colors[-1]

crowd_colors = ["#22c55e", "#eab308", "#f97316", "#dc2626"]
transport_colors = ["#eff6ff", "#93c5fd", "#3b82f6", "#1d4ed8"]
pressure_colors = ["#22c55e", "#eab308", "#f97316", "#dc2626"]

for feature in features:
    p = feature["properties"]

    crowd = int(p.get("crowd_count", 0))
    transport = int(p.get("transport_count", 0))
    ratio = float(p.get("crowd_transport_ratio", crowd / max(transport, 1)))

    p["crowd_color"] = color_for(
        crowd, [100, 200, 300, float("inf")], crowd_colors
    )
    p["transport_color"] = color_for(
        transport, [2, 5, 8, float("inf")], transport_colors
    )
    p["pressure_color"] = color_for(
        ratio, [20, 40, 70, float("inf")], pressure_colors
    )

    p["crowd_transport_ratio"] = round(ratio, 2)

center_lat = sum(
    f["properties"]["latitude"] for f in features
) / len(features)

center_lon = sum(
    f["properties"]["longitude"] for f in features
) / len(features)

m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=13,
    tiles=None
)

folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Tiles © Esri",
    name="Street Map",
    overlay=False,
    control=False
).add_to(m)

def initial_style(feature):
    return {
        "fillColor": feature["properties"]["crowd_color"],
        "color": "#334155",
        "weight": 1,
        "fillOpacity": 0.72
    }

layer = folium.GeoJson(
    geojson,
    name="H3 Mobility Cells",
    style_function=initial_style,
    tooltip=GeoJsonTooltip(
        fields=["h3_index", "crowd_count", "transport_count"],
        aliases=["H3 Cell:", "Crowd:", "Transport units:"]
    ),
    popup=GeoJsonPopup(
        fields=[
            "h3_index",
            "resolution",
            "crowd_count",
            "crowd_level",
            "buses_present",
            "bus_trips_per_hour",
            "other_transit_count",
            "transport_count",
            "crowd_transport_ratio"
        ],
        aliases=[
            "H3 Index:",
            "Resolution:",
            "Crowd Count:",
            "Crowd Level:",
            "Buses Present:",
            "Bus Trips / Hour:",
            "Other Transit:",
            "Transport Count:",
            "Crowd / Transport Ratio:"
        ],
        labels=True
    )
).add_to(m)

layer_name = layer.get_name()

controls = """
<div style="
position:fixed;top:15px;left:60px;z-index:9999;
background:white;padding:14px;border-radius:10px;
box-shadow:0 2px 10px #777;font-family:Arial;
">
<strong>URBANFLOW AI</strong><br>
<small>H3 Mobility Intelligence · Demo Data</small>
<hr style="margin:8px 0">
<button onclick="setH3Mode('crowd')">Crowd Density</button>
<button onclick="setH3Mode('transport')">Transport Activity</button>
<button onclick="setH3Mode('pressure')">Mobility Pressure</button>
<p id="mode-label" style="font-size:12px;margin-bottom:0">
Showing: Crowd Density
</p>
</div>
"""

m.get_root().html.add_child(folium.Element(controls))

javascript = f"""
<script>
function setH3Mode(mode) {{
    var layer = {layer_name};

    layer.eachLayer(function(cell) {{
        var p = cell.feature.properties;
        var color = p.crowd_color;

        if (mode === "transport") {{
            color = p.transport_color;
        }} else if (mode === "pressure") {{
            color = p.pressure_color;
        }}

        cell.setStyle({{
            fillColor: color,
            color: "#334155",
            weight: 1,
            fillOpacity: 0.72
        }});
    }});

    var labels = {{
        crowd: "Crowd Density",
        transport: "Transport Activity",
        pressure: "Mobility Pressure"
    }};

    document.getElementById("mode-label").innerText =
        "Showing: " + labels[mode];
}}
</script>
"""

m.get_root().html.add_child(folium.Element(javascript))

folium.LayerControl(collapsed=False).add_to(m)

m.save(OUTPUT)

print("UrbanFlow AI heatmap generated successfully.")
print(f"Cells visualized: {len(features)}")
print(f"Output: {OUTPUT}")
