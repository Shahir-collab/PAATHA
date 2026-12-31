# PAATHA (പാത) — Kerala Unified Smart Transport Platform

> **Every Journey, One Platform.**

PAATHA is an integrated multimodal transport discovery, infrastructure intelligence, journey planning, fleet management, and safety platform initially built for **Kerala, India** (covering all 14 districts).

## Repository Structure

```text
paatha/
├── backend/
│   ├── alembic/                  # Database migrations (PostgreSQL 15+/PostGIS ready)
│   ├── app/
│   │   ├── algorithms/           # Sensor fusion, clustering, ETA, geofence, state machine
│   │   ├── api/routes/           # REST & WebSocket endpoints (/api/* and /api/v1/*)
│   │   ├── core/                 # Settings, DB/PostGIS detection, RBAC JWT security, Redis
│   │   ├── models/               # SQLAlchemy models (Transport Infrastructure + SRS domain)
│   │   ├── osm/                  # Overpass client, QL templates, boundaries, parser, validator, deduplicator, exporter
│   │   ├── schemas/              # Pydantic schemas
│   │   ├── services/             # Spatial queries, GTFS/KSRTC importer, multimodal journey planner
│   │   ├── utils/                # Geo & formatting utilities
│   │   └── workers/              # Background workers
│   ├── scripts/
│   │   ├── seed_database.py      # Syncs boundaries, bootstrap users, and GTFS/seed datasets
│   │   └── import_kerala_osm.py  # CLI for Kerala/district Overpass API extraction & GeoJSON export
│   └── tests/                    # Automated pytest suite (mocked Overpass + isolated async API tests)
├── web/                          # React + TypeScript + Vite + Leaflet web portal (Kerala Emerald theme + PAATU)
├── mobile/                       # Expo / React Native TypeScript passenger app (Kerala Emerald theme + PAATU)
├── simulator/                    # Telemetry simulation package
├── data/
│   ├── boundaries/               # Verified OSM GeoJSON boundaries (Kerala state + all 14 districts)
│   ├── exports/                  # Generated GeoJSON/CSV/JSON infrastructure exports
│   ├── raw/                      # KSRTC district-wise operational performance CSV
│   └── seed/                     # Seed depots, routes, services, stops
└── docs/                         # Setup, API Reference, Overpass Data Collection & Implementation Report
```

## Quick Start

### 1. Backend & Database
```bash
cd paatha/backend
cp .env.example .env
# Using existing venv at paatha/.venv
../.venv/Scripts/python.exe -m alembic upgrade head
../.venv/Scripts/python.exe -m scripts.seed_database --include-ksrtc
../.venv/Scripts/python.exe -m scripts.import_kerala_osm --scope district --district Ernakulam --export-geojson ../data/exports/sample_export.geojson
../.venv/Scripts/python.exe -m uvicorn app.main:app --reload --port 8000
```
API docs: `http://localhost:8000/docs`

### 2. Web Portal (Map, Planner, Admin OSM Dashboard & Operator Portal)
```bash
cd paatha/web
npm install
npm run dev
```
Open `http://localhost:5173`.

### 3. Automated Tests
```bash
cd paatha/backend
../.venv/Scripts/python.exe -m pytest tests/ -v
```

## Documentation
- [Setup Guide](docs/SETUP.md)
- [API Reference](docs/API.md)
- [OSM & Overpass Data Collection Guide](docs/DATA_COLLECTION.md)
- [Implementation & External Partner Requirements](docs/IMPLEMENTATION_REPORT.md)

## Legal & Data Attribution
- OpenStreetMap infrastructure data: **© OpenStreetMap contributors (ODbL 1.0)**.
- OSM records are imported with `verification_status="osm_imported"` and are never labelled as officially verified or guaranteed active bus/ferry schedules without operator confirmation.
