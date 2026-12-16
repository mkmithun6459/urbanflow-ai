
import ast
import pandas as pd
import folium
import h3
from branca.element import JsCode
from pathlib import Path

# ==========================================
# ERROR 404 | H3 CELL EXPLORER
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "mandya_h3_grid.csv"
OUTPUT_FILE = BASE_DIR / "data" / "mandya_h3_explorer.html"

# Load H3 dataset
df = pd.read_csv(DATA_FILE)

# Calculate map centre
center_lat = df["latitude"].mean()
center_lon = df["longitude"].mean()

# Create map
m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=13,
    tiles=None
)

# Add geographical basemap
folium.TileLayer(
    tiles=(
        "https://server.arcgisonline.com/"
        "ArcGIS/rest/services/World_Street_Map/"
        "MapServer/tile/{z}/{y}/{x}"
    ),
    attr="Tiles © Esri",
    name="Street Map",
    overlay=False,
    show=True
).add_to(m)

# ==========================================
# H3 CELL PROCESSING
# ==========================================


# ==========================================
# H3 CELL PROCESSING + INTERACTIVE SELECTION
# ==========================================

cell_set = set(df["h3_index"].astype(str))

features = []
total_neighbors = 0

for _, row in df.iterrows():

    cell = str(row["h3_index"])

    # Read H3 boundary (latitude, longitude)
    boundary = ast.literal_eval(row["boundary"])

    # Find immediate H3 neighbours
    neighbors = set(h3.grid_disk(cell, 1))

    # Keep only neighbours in our Mandya grid
    available_neighbors = sorted(
        (neighbors & cell_set) - {cell}
    )

    neighbor_count = len(available_neighbors)
    total_neighbors += neighbor_count

    # Convert coordinates to GeoJSON order:
    # [longitude, latitude]
    coordinates = [
        [lon, lat] for lat, lon in boundary
    ]

    # Close polygon ring
    coordinates.append(coordinates[0])

    # Popup information
    popup_html = f"""
    <div style="font-family:Arial;width:230px">
        <h3 style="color:#2563eb">H3 Cell Explorer</h3>
        <b>H3 Index:</b><br>{cell}<br><br>
        <b>Resolution:</b> {row['resolution']}<br><br>
        <b>Latitude:</b> {row['latitude']:.6f}<br>
        <b>Longitude:</b> {row['longitude']:.6f}<br><br>
        <b>Area:</b> {row['area_km2']:.4f} km²<br><br>
        <b>Available neighbours:</b> {neighbor_count}
    </div>
    """

    features.append({
        "type": "Feature",
        "properties": {
            "h3_index": cell,
            "neighbors": available_neighbors,
            "popup_html": popup_html
        },
        "geometry": {
            "type": "Polygon",
            "coordinates": [coordinates]
        }
    })

# Create GeoJSON FeatureCollection
geojson_data = {
    "type": "FeatureCollection",
    "features": features
}

# JavaScript: interactive cell selection
interaction_js = JsCode("""
function(feature, layer) {

    // Register every H3 layer
    window.h3Layers = window.h3Layers || {};

    var cell = feature.properties.h3_index;

    window.h3Layers[cell] = layer;

    // Default cell appearance
    var defaultStyle = {
        color: "#1e40af",
        weight: 1.5,
        fillColor: "#3b82f6",
        fillOpacity: 0.35
    };

    // Click event
    layer.on("click", function(e) {

        // Reset all cells to blue
        Object.values(window.h3Layers).forEach(
            function(item) {
                item.setStyle(defaultStyle);
            }
        );

        // Get selected cell's neighbours
        var neighbours = feature.properties.neighbors;

        // Highlight available neighbours in green
        neighbours.forEach(function(neighbour) {

            var neighbourLayer =
                window.h3Layers[neighbour];

            if (neighbourLayer) {
                neighbourLayer.setStyle({
                    color: "#15803d",
                    weight: 2,
                    fillColor: "#22c55e",
                    fillOpacity: 0.65
                });

                neighbourLayer.bringToFront();
            }
        });

        // Highlight selected cell in orange
        layer.setStyle({
            color: "#b45309",
            weight: 3,
            fillColor: "#f59e0b",
            fillOpacity: 0.85
        });

        layer.bringToFront();

        // Open cell information
        layer.openPopup(e.latlng);
    });

    // Attach popup
    layer.bindPopup(
        feature.properties.popup_html
    );

    // Mouse hover effect
    layer.on("mouseover", function() {
        layer.setStyle({
            weight: 2.5
        });
    });

    layer.on("mouseout", function() {
        if (layer !== window.selectedH3Layer) {
            // Selection colours are maintained on click.
        }
    });
}
""")

# Draw interactive H3 GeoJSON layer
h3_layer = folium.GeoJson(
    geojson_data,
    name="Interactive H3 Grid",

    style_function=lambda feature: {
        "color": "#1e40af",
        "weight": 1.5,
        "fillColor": "#3b82f6",
        "fillOpacity": 0.35
    },

    on_each_feature=interaction_js,

    tooltip=folium.GeoJsonTooltip(
        fields=["h3_index"],
        aliases=["H3 Index:"]
    )
)

h3_layer.add_to(m)


# ==========================================
# DASHBOARD STATISTICS
# ==========================================

stats_html = f"""
<div style="
position:fixed;
top:15px;
left:60px;
z-index:9999;
background:#0f172a;
color:white;
padding:15px 20px;
border-radius:10px;
font-family:Arial;
box-shadow:0 2px 10px #555;
">

<h3 style="margin:0 0 10px 0">
ERROR 404 | H3 ENGINE
</h3>

<b>Total H3 Cells:</b> {len(df)}<br>
<b>Resolution:</b> {df['resolution'].iloc[0]}<br>
<b>Total Cell Area:</b>
{df['area_km2'].sum():.3f} km²<br>

<b>Average Neighbours:</b>
{total_neighbors / len(df):.2f}

</div>
"""

m.get_root().html.add_child(
    folium.Element(stats_html)
)

# Fit map to generated cells
bounds = [
    [df["latitude"].min(), df["longitude"].min()],
    [df["latitude"].max(), df["longitude"].max()]
]

m.fit_bounds(bounds)

folium.LayerControl().add_to(m)

# Save output
m.save(str(OUTPUT_FILE))

print("=" * 45)
print("ERROR 404 | H3 CELL EXPLORER")
print("=" * 45)

print("Total cells:", len(df))
print("Resolution:", df["resolution"].iloc[0])
print("Average neighbours:", round(
    total_neighbors / len(df), 2
))

print("Map generated successfully!")
print("Output:", OUTPUT_FILE)
