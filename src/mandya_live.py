
from datetime import datetime, timezone
from typing import Optional

import sqlite3
import h3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DB = "data/mandya_live.db"
RESOLUTION = 8

app = FastAPI(title="UrbanFlow AI - Mandya Mobility API")


def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    con = connect()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS bus_positions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vehicle_id TEXT NOT NULL,
        route_id TEXT,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL,
        h3_index TEXT NOT NULL,
        recorded_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS crowd_observations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source TEXT NOT NULL,
        location_id TEXT,
        h3_index TEXT NOT NULL,
        people_count INTEGER NOT NULL,
        recorded_at TEXT NOT NULL
    );
    """)
    con.commit()
    con.close()


init_db()


class GPSUpdate(BaseModel):
    vehicle_id: str
    route_id: Optional[str] = None
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class CrowdUpdate(BaseModel):
    source: str
    location_id: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    people_count: int = Field(ge=0)


@app.get("/")
def home():
    return {
        "service": "UrbanFlow AI Mandya",
        "status": "online",
        "h3_resolution": RESOLUTION
    }


@app.post("/api/gps")
def receive_gps(update: GPSUpdate):
    cell = h3.latlng_to_cell(
        update.latitude, update.longitude, RESOLUTION
    )
    now = datetime.now(timezone.utc).isoformat()

    con = connect()
    con.execute("""
        INSERT INTO bus_positions
        (vehicle_id, route_id, latitude, longitude, h3_index, recorded_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        update.vehicle_id, update.route_id,
        update.latitude, update.longitude, cell, now
    ))
    con.commit()
    con.close()

    return {
        "accepted": True,
        "vehicle_id": update.vehicle_id,
        "h3_index": cell,
        "recorded_at": now
    }


@app.post("/api/crowd")
def receive_crowd(update: CrowdUpdate):
    cell = h3.latlng_to_cell(
        update.latitude, update.longitude, RESOLUTION
    )
    now = datetime.now(timezone.utc).isoformat()

    con = connect()
    con.execute("""
        INSERT INTO crowd_observations
        (source, location_id, h3_index, people_count, recorded_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        update.source, update.location_id,
        cell, update.people_count, now
    ))
    con.commit()
    con.close()

    return {
        "accepted": True,
        "h3_index": cell,
        "people_count": update.people_count,
        "recorded_at": now
    }


@app.get("/api/mandya/live")
def live_summary():
    con = connect()

    buses = con.execute("""
        SELECT vehicle_id, route_id, latitude, longitude,
               h3_index, MAX(recorded_at) AS recorded_at
        FROM bus_positions
        GROUP BY vehicle_id
    """).fetchall()

    crowds = con.execute("""
        SELECT h3_index, SUM(people_count) AS people_count,
               MAX(recorded_at) AS recorded_at
        FROM crowd_observations
        GROUP BY h3_index
    """).fetchall()

    con.close()

    return {
        "city": "Mandya",
        "data_status": "live_ingestion",
        "unique_vehicles": len(buses),
        "vehicles": [dict(x) for x in buses],
        "crowd_cells": [dict(x) for x in crowds]
    }


@app.get("/api/mandya/cells")
def cell_summary():
    con = connect()

    rows = con.execute("""
        SELECT h3_index,
               COUNT(DISTINCT vehicle_id) AS buses,
               MAX(recorded_at) AS last_bus_update
        FROM bus_positions
        GROUP BY h3_index
    """).fetchall()

    con.close()
    return {"cells": [dict(row) for row in rows]}

