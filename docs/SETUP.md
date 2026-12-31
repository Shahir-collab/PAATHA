# PAATHA Setup Instructions

## Prerequisites
- Python 3.11+ (tested on Python 3.13.5)
- Node.js 18+ (tested on Node v22.24.0)
- PostgreSQL 15+ (PostgreSQL 17 verified; PostGIS optional and auto-detected at runtime)
- Redis 7+ (optional for live telemetry streaming)

## 1. Environment Configuration
Copy `paatha/backend/.env.example` to `paatha/backend/.env` and configure:
- `DATABASE_URL`: `postgresql+asyncpg://paatha:paatha@localhost:5432/paatha`
- `ENABLE_POSTGIS`: `auto` (uses `ST_DWithin`/`ST_Distance` and GiST indexes when PostGIS extension is installed; automatically falls back to indexed bounding-box + exact spherical Haversine on plain PostgreSQL)
- `JWT_SECRET`: long random signing key
- `OVERPASS_URL`: `https://overpass-api.de/api/interpreter` (or self-hosted mirror)
- `OSM_DATA_SOURCE_MODE`: `overpass` | `mirror` | `local_extract`

## 2. Database Setup & Migrations
```powershell
# Enable PostGIS if installed on PostgreSQL server (requires superuser):
# psql -U postgres -d paatha -c "CREATE EXTENSION IF NOT EXISTS postgis;"

cd paatha/backend
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -m alembic upgrade head
```

## 3. Seed Verified Boundaries, Bootstrap Accounts & Local GTFS Data
```powershell
cd paatha/backend
..\.venv\Scripts\python.exe -m scripts.seed_database --include-ksrtc --ksrtc-max-stops 3000
```
Default local bootstrap accounts:
- **System Admin**: `admin@paatha.org` / `ChangeMeAdmin123!`
- **Operator Admin**: `operator@paatha.org` / `Operator123!`

## 4. Run Backend API Server
```powershell
cd paatha/backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## 5. Run Web Frontend (Map-First Planner, Admin Dashboard & Operator Portal)
```powershell
cd paatha/web
npm install
npm run dev
# Or build production static bundle:
npm run build
```

## 6. Mobile Typecheck (Expo / React Native)
```powershell
cd paatha/mobile
npx tsc --noEmit
```
