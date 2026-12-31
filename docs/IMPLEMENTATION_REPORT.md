# PAATHA Implementation & Readiness Report

## Implemented in Software (Verified)
1. **Transport Infrastructure Collection Module (`app/osm/`)**:
   - Configurable Overpass client (`OverpassApiClient`) with compliant `User-Agent`/`Accept` headers, slot/interval throttling, SHA-256 disk/memory caching, exponential backoff retries on `429/502/503/504`/timeouts, and `LocalExtractDataSource` abstraction for self-hosted/extract migration.
   - Seven modular Overpass QL query templates (`bus.ql`, `railway.ql`, `metro.ql`, `ferry.ql`, `airport.ql`, `taxi.ql`, `parking_interchange.ql`) supporting Kerala-wide, 14-district, city, and custom bounding-box extraction.
   - Verified OSM administrative polygon boundaries for Kerala State and all 14 districts (`data/boundaries/`).
   - Normalization preserving English & Malayalam (`name:ml`) names, explicit `stop_area` relation linking, quality scoring, composite `(osm_type, osm_id)` upsert, and proximity duplicate flagging.
   - GeoJSON, CSV, and JSON export endpoints with ODbL attribution and timestamps.
2. **Database & Spatial Layer**:
   - Alembic migration `001_paatha_schema` applied to PostgreSQL 17 (`35` domain tables).
   - PostGIS (`GEOGRAPHY(Point, 4326)`, `ST_DWithin`, `GIST` index) auto-detected and activated when PostGIS extension is installed; portable bounding-box + Haversine SQL fallback active when PostGIS is unavailable.
3. **GTFS & Local Kerala Datasets**:
   - Importer (`app/services/gtfs_importer.py`) tested against `KMRLOpenData`, `KochiTransport`, `kerala-ksrtc`, `ksrtc_data_sets_11.xls`, and seed JSON/CSV datasets.
4. **SRS v1.1 APIs**:
   - Multimodal Journey Planner (`/api/v1/planner/`), Fleet & Bulk CSV Importer (`/api/v1/fleet/`), Capability-Gated Ticketing (`/api/v1/ticketing/`), Safety/Disruptions/Community Reports/Trip Share/SOS (`/api/v1/safety/`), School Transport RBAC Isolation (`/api/v1/school/`), and Auth/DPDP Privacy Requests (`/api/auth/`).
5. **UI/UX (`paatha/web` & `paatha/mobile`)**:
   - **Kerala Emerald – Smart Mobility** design system (`#064E3B`, `#071713`, `#0B2E2B`, `#A3E635`, `#102820`, `#F0FDF4`, `#9CB8A9`), light/dark themes, EN/ML localization, accessible Simple Mode, and the **PAATU** mascot across all key states.

## Requires External Data, Partnerships, or Deployment Infrastructure
- **Real-time KSRTC / Private Bus / Water Metro Feeds**: Live GPS vehicle positions (`GTFS-Realtime`), official KSRTC VTMS / Suraksha Mitr (AIS-140) telemetry exchange, and operator timetable APIs require formal data-sharing authorizations and credentials.
- **Commercial Ticketing & Payment Settlement**: UPI/gateway tokenisation (`FR-060`) and ticket issuance require approved Indian payment gateway merchant onboarding and operator settlement agreements (currently implemented with an idempotent capability-gated ledger ready for gateway adapter plug-in).
- **Rail, Flight & Ride-Hailing Bookings**: Official IRCTC/CRIS railway APIs, airline aggregators, and ride-hailing partner keys require commercial agreements; PAATHA provides discovery and honest estimates/hand-offs until authorised.
- **SMS / IVR Telecom Gateway & Hardware Pilot**: SMS/IVR departure delivery (`FR-121`) requires telecom aggregator integration; ESP32/LoRaWAN vehicle edge telemetry requires field hardware pilot and compatibility verification.
- **PostGIS Server Extension**: PostgreSQL 17 on the local Windows machine does not have the PostGIS binary extension installed (non-superuser role); installing PostGIS on the production Linux/cloud PostgreSQL host enables native GiST geography indexing automatically via `ENABLE_POSTGIS=auto`.
