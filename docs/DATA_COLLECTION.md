# OpenStreetMap & Overpass Data Collection Guide

## Architecture
PAATHA ingests Kerala transport infrastructure through a modular pipeline:

`Overpass API (or Local Extract / Mirror)` → `OverpassApiClient` (rate-limit, cache, retry) → `OsmResponseParser` → `OsmFacilityNormalizer` → `FacilityValidator` (coordinates + verified OSM Kerala polygon + quality scoring) → `FacilityDeduplicator` → `PostgreSQL / PostGIS` → `OsmImportJob` + `REST API`.

## Query Design (`app/osm/queries/*.ql`)
Queries are separated by transport category (`bus`, `railway`, `metro`, `ferry`, `airport`, `taxi`, `parking_interchange`) to avoid public Overpass timeouts and retrieve `out body center meta;` for nodes, ways, and relations.

## Verified Kerala Administrative Boundaries
`paatha/data/boundaries/kerala_state.geojson` and `kerala_districts.geojson` store exact OSM administrative boundary polygons (`ISO3166-2=IN-KL`, `admin_level=4` and all 14 `admin_level=5` districts) so:
1. District extraction targets exact Overpass relation area IDs (`3600000000 + relation_id`).
2. Coordinate validation enforces Point-in-Polygon containment rather than rough bounding boxes.

## CLI Data Collection Commands
```powershell
cd paatha/backend

# 1. Import a single Kerala district (recommended for fast targeted syncs)
..\.venv\Scripts\python.exe -m scripts.import_kerala_osm --scope district --district Ernakulam --export-geojson ../data/exports/sample_export.geojson

# 2. Import specific categories for Thiruvananthapuram
..\.venv\Scripts\python.exe -m scripts.import_kerala_osm --scope district --district Thiruvananthapuram --categories railway metro bus ferry

# 3. Import all of Kerala
..\.venv\Scripts\python.exe -m scripts.import_kerala_osm --scope kerala
```

## Legal & Data Quality Rules
- Attribution `© OpenStreetMap contributors (ODbL)` is preserved across DB records, UI maps, and GeoJSON/CSV/JSON exports.
- Imported records always start with `verification_status = "osm_imported"` and are never mislabeled as government-verified.
- Unnamed stops are retained as `data_quality_status = "incomplete"` rather than deleted.
- Proximity matches within 35m are flagged (`duplicate_review_status = "flagged"`) for human review rather than blindly merged.
