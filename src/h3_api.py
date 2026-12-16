
from pathlib import Path

import h3
import pandas as pd
from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="ERROR 404 - H3 Geospatial API",
    description="H3 spatial intelligence module for UrbanFlow AI",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "mandya_h3_aggregated.csv"

df = pd.read_csv(DATA_FILE)
df = df.set_index("h3_index", drop=False)


@app.get("/")
def home():
    return {
        "project": "ERROR 404 H3 Module",
        "status": "running",
        "total_cells": len(df)
    }


@app.get("/cells")
def get_cells():
    return {
        "total": len(df),
        "cells": df.to_dict(orient="records")
    }


@app.get("/cell/{h3_index}")
def get_cell(h3_index: str):
    if h3_index not in df.index:
        raise HTTPException(status_code=404, detail="H3 cell not found")

    record = df.loc[h3_index].to_dict()

    record["center"] = h3.cell_to_latlng(h3_index)
    record["boundary"] = h3.cell_to_boundary(h3_index)
    record["resolution"] = h3.get_resolution(h3_index)

    return record


@app.get("/cell/{h3_index}/neighbors")
def get_neighbors(h3_index: str):
    if not h3.is_valid_cell(h3_index):
        raise HTTPException(status_code=400, detail="Invalid H3 index")

    neighbors = [
        cell for cell in h3.grid_disk(h3_index, 1)
        if cell != h3_index
    ]

    return {
        "h3_index": h3_index,
        "neighbors": neighbors,
        "count": len(neighbors)
    }


@app.get("/geojson")
def get_geojson():
    import json

    path = BASE_DIR / "data" / "mandya_h3_mobility.geojson"

    with open(path, encoding="utf-8") as file:
        return json.load(file)
