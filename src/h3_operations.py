
import h3


def get_cell(latitude: float, longitude: float, resolution: int = 8):
    """Convert coordinates into an H3 cell."""
    return h3.latlng_to_cell(latitude, longitude, resolution)


def get_cell_center(h3_index: str):
    """Return the centre coordinates of an H3 cell."""
    return h3.cell_to_latlng(h3_index)


def get_cell_boundary(h3_index: str):
    """Return the boundary coordinates of an H3 cell."""
    return h3.cell_to_boundary(h3_index)


def get_cell_neighbors(h3_index: str, radius: int = 1):
    """Return neighbouring cells, excluding the original cell."""
    cells = h3.grid_disk(h3_index, radius)
    return sorted(cell for cell in cells if cell != h3_index)


def get_cell_resolution(h3_index: str):
    """Return the resolution of an H3 cell."""
    return h3.get_resolution(h3_index)


def get_cell_area(h3_index: str):
    """Return the approximate area in square kilometres."""
    return h3.cell_area(h3_index, unit="km^2")
