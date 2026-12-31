# PAATHA REST API Reference (v1.1)

Interactive OpenAPI / Swagger UI is served at `/docs` and ReDoc at `/redoc`.

## 1. Transport Infrastructure API (`/api/v1/transport/`)
| Method | Path | Description | Auth |
|---|---|---|---|
| `GET` | `/api/v1/transport/facilities/` | List facilities with filters (`category`, `facility_type`, `district`, `city`, `name`, `bbox`, `verification_status`, `quality_status`, `page`, `page_size`) | Public |
| `GET` | `/api/v1/transport/facilities/{id}/` | Detailed facility view with preserved `osm_tags` and explicit `relationships` | Public |
| `GET` | `/api/v1/transport/facilities/nearby/` | Nearby facilities (`lat`, `lon`, `radius_km`, `category`, `district`, `limit`) via PostGIS or spatial fallback | Public |
| `GET` | `/api/v1/transport/facilities/search/` | Search English, Malayalam (`local_name`), alternate names, city & stop code | Public |
| `GET` | `/api/v1/transport/facilities/export/` | Export filtered dataset (`format=geojson\|csv\|json`, `district`, `category`) with ODbL attribution | Public |
| `POST` | `/api/v1/transport/facilities/{id}/suggest-correction/` | Submit community correction suggestion (held as `pending_review` per BR-010) | Optional |
| `GET` | `/api/v1/transport/categories/` | List supported OSM transport categories with counts | Public |
| `GET` | `/api/v1/transport/districts/` | All 14 Kerala districts with OSM area IDs, Malayalam names, and optional GeoJSON polygons | Public |
| `GET` | `/api/v1/transport/statistics/` | Infrastructure totals, breakdowns, duplicate & incomplete counts, last import status | Public |
| `GET` | `/api/v1/transport/coverage/` | 14-district × 7-category coverage matrix | Public |

## 2. Admin OSM Import & Governance API (`/api/v1/admin/`)
Requires Bearer JWT (`role=admin` or `operator_admin`).
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/v1/admin/osm/import/` | Trigger Kerala, district, city, or bbox extraction (non-blocking by default) |
| `POST` | `/api/v1/admin/osm/import/district/` | Trigger extraction for a selected Kerala district |
| `GET` | `/api/v1/admin/osm/import-history/` | View paginated import logs and per-category stats |
| `GET` | `/api/v1/admin/osm/import-history/{job_id}/` | Poll status of a specific background import job |
| `POST` | `/api/v1/admin/osm/import/{job_id}/retry/` | Retry a failed or partially failed import job |
| `GET` | `/api/v1/admin/osm/duplicates/` | List flagged geographical duplicate candidates for human review |
| `POST` | `/api/v1/admin/osm/duplicates/{id}/resolve/` | Resolve duplicate (`confirm_duplicate` \| `mark_distinct`) |
| `POST` | `/api/v1/admin/transport/facilities/{id}/verify/` | Promote verification (`automatically_validated`, `operator_verified`, `admin_verified`) |
| `POST` | `/api/v1/admin/transport/facilities/{id}/correct/` | Apply audited correction or approve community suggestion |
| `POST` | `/api/v1/admin/datasets/import-local/` | Import KMRL, KochiTransport, KSRTC seed/GTFS datasets |
| `GET` | `/api/v1/admin/audit-logs/` | View tamper-evident administrative audit records (`admin` only) |

## 3. Multimodal Planner, Fleet, Safety, Ticketing & School APIs
- **Journey Planner (`/api/v1/planner/`)**: `POST /plan/`, `POST /replan/`, `GET /sms-departures/`
- **Fleet & Operator (`/api/v1/fleet/`)**: `GET/POST /operators/`, `GET/POST /vehicles/`, `GET /vehicles/verify/{identifier}/`, `GET/POST /maintenance/`, `GET/POST /incidents/`, `POST /bulk-import/`, `GET /analytics/`
- **Safety & Disruptions (`/api/v1/safety/`)**: `GET/POST /disruptions/`, `GET/POST /community-reports/`, `POST /trip-share/`, `GET /trip-share/{token}/`, `POST /trip-share/{token}/revoke/`, `GET /emergency-contacts/`, `POST /sos/`
- **Ticketing (`/api/v1/ticketing/`)**: `POST /purchase/`, `GET /wallet/`, `POST /validate/`, `POST /{id}/refund/`
- **School Transport (`/api/v1/school/`)**: `GET/POST /routes/`, `POST /riders/`, `POST /trips/{id}/event/`, `GET /guardian/my-children/`
- **Core Auth & Tracking (`/api/*`)**: `/api/auth/*`, `/api/stops/*`, `/api/routes/*`, `/api/buses/*`, `/api/nearby/*`, `/api/search/*`, `/api/journeys/*`, `/api/reports/*`, `/api/favorites/*`, `/api/notifications/*`, `/api/stats/*`, `/ws/buses/live`
