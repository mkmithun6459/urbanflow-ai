# UrbanFlow AI

Urban mobility intelligence platform using H3 geospatial indexing.

## Features
- H3 grid generation and exploration
- Interactive mobility visualisation
- Bengaluru BMTC live GPS integration
- H3-based bus concentration analysis
- Mandya FastAPI GPS ingestion
- Crowd observation API
- SQLite data storage

## Setup

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

## Run Mandya API

python -m uvicorn src.mandya_live:app --reload --port 8000

## API Documentation

http://127.0.0.1:8000/docs

## Important
Mandya GPS and crowd endpoints are ingestion prototypes.
Real Mandya GPS devices and authorised camera feeds are
required for genuine live observations.
