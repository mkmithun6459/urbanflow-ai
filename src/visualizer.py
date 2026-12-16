
import folium
import pandas as pd
import ast
from pathlib import Path

# Load generated H3 dataset
df = pd.read_csv("data/mandya_h3_grid.csv")

# Create map centred on Mandya
m = folium.Map(
    location=[12.522, 76.895],
    zoom_start=13,
    tiles=None
)

# Use CARTO basemap instead of OSM standard tiles
folium.TileLayer(
    tiles=(
        "https://server.arcgisonline.com/"
        "ArcGIS/rest/services/World_Street_Map/"
        "MapServer/tile/{z}/{y}/{x}"
    ),
    attr="Tiles © Esri",
    name="Esri World Street Map",
    overlay=False,
    control=True,
    show=True
).add_to(m)

# Colour scale for H3 cells
colors = [
    "#2563eb",
    "#0d9488",
    "#16a34a"
]

# Draw each H3 hexagon
for _, row in df.iterrows():

    boundary = ast.literal_eval(row["boundary"])

    folium.Polygon(
        locations=boundary,
        color="#1e40af",
        weight=1.5,
        fill=True,
        fill_color=colors[0],
        fill_opacity=0.35,
        tooltip=f"""
        H3 Index: {row['h3_index']}<br>
        Resolution: {row['resolution']}<br>
        Area: {row['area_km2']:.4f} km²<br>
        Latitude: {row['latitude']:.5f}<br>
        Longitude: {row['longitude']:.5f}
        """
    ).add_to(m)

# Fit map to all generated cells
bounds = [
    [df["latitude"].min(), df["longitude"].min()],
    [df["latitude"].max(), df["longitude"].max()]
]

m.fit_bounds(bounds)

# Save interactive map
output = Path("data/mandya_h3_map.html")
folium.LayerControl().add_to(m)
m.save(str(output))

print("===== ERROR 404 H3 VISUALIZER =====")
print("Total cells displayed:", len(df))
print("Map saved:", output.resolve())
print("Open the HTML file in your browser.")
