
import h3

# Mandya coordinates
latitude = 12.522
longitude = 76.895

resolution = 8

# Generate H3 cell
cell = h3.latlng_to_cell(
    latitude,
    longitude,
    resolution
)

# Extract information
center = h3.cell_to_latlng(cell)
boundary = h3.cell_to_boundary(cell)
neighbors = h3.grid_disk(cell, 2)

print("===== ERROR 404 | H3 ENGINE =====")

print("\nH3 Cell:", cell)
print("Resolution:", h3.get_resolution(cell))

print("\nCell Centre:", center)

print("\nCell Boundary:")
for point in boundary:
    print(point)

print("\nNeighbouring Cells:", len(neighbors))

print("\nCell Area:",
      h3.cell_area(cell, unit="km^2"), "km²")
