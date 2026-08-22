# PAATHA — Crowdsourced Real-Time Bus Tracking for Kerala

> Your Bus. Your Journey. Live.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![React Native](https://img.shields.io/badge/React_Native-Expo-02569B.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-PostGIS-336791.svg)
![Redis](https://img.shields.io/badge/Redis-7+-DC382D.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)

## Overview
A hardware-free crowdsourced public transport intelligence platform that uses passenger smartphones as distributed sensing devices to estimate real-time bus movement, stop events, delays, and ETA. Built specifically for Kerala's public transport network.

## Architecture

```mermaid
graph TD
    Mobile(Mobile App - React Native)
    API(FastAPI Gateway)
    Queue[(Redis Queue)]
    Workers(Python Workers)
    Fusion(Sensor Fusion Engine)
    DB[(PostgreSQL + PostGIS)]
    WS(WebSocket Server)

    Mobile -- Telemetry --> API
    API -- Enqueue --> Queue
    Queue -- Process --> Workers
    Workers -- Combine Data --> Fusion
    Fusion -- Store/Update --> DB
    Fusion -- Publish --> WS
    WS -- Real-time Updates --> Mobile
```

## Features
- **Crowdsourced GPS tracking** via passenger phones
- **Virtual Bus creation** from multiple phone sensors
- **Sensor fusion** with outlier rejection
- **Bus matching** to scheduled services
- **Stop detection** via geofencing
- **Traffic vs incident classification**
- **Passenger exit detection**
- **ETA calculation**
- **Confidence scoring**
- **Real-time updates** via WebSocket
- **11 simulation scenarios** for testing
- **Malayalam + English** support
- **Light/Dark mode** support
- **Privacy-by-design** approach
- **V2-ready architecture**

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python 3.11, FastAPI, SQLAlchemy (async) |
| Database | PostgreSQL 15, PostGIS |
| Cache/Queue | Redis 7 |
| Mobile App | React Native (Expo), TypeScript, Zustand, TanStack Query, react-native-maps |
| Simulator | Python |

## Project Structure

```
paatha/
├── backend/
│   ├── app/
│   │   ├── algorithms/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── utils/
│   │   └── workers/
│   ├── tests/
│   └── scripts/
├── mobile/
│   ├── app/
│   ├── assets/
│   ├── components/
│   ├── hooks/
│   ├── lib/
│   └── store/
└── simulator/
```

## Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ with PostGIS
- Redis 7+
- Expo CLI

## Quick Start

### 1. Clone & Setup
```bash
git clone https://github.com/yourusername/paatha.git
cd paatha
```

### 2. Backend Setup
```bash
cd backend
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Unix:
# source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your database credentials
```

### 3. Database Setup
```bash
# Create PostgreSQL database
createdb paatha
# Enable PostGIS
psql -d paatha -c "CREATE EXTENSION postgis;"
# Run migrations
alembic upgrade head
# Seed demo data
python -m scripts.seed_database
```

### 4. Start Backend
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
# API docs: http://localhost:8000/docs
```

### 5. Start Workers
```bash
# In separate terminals:
python -m app.workers.telemetry_worker
python -m app.workers.bus_state_worker
```

### 6. Mobile Setup
```bash
cd mobile
npm install
cp .env.example .env
# Edit .env with API URL
npx expo start
```

### 7. Run Simulator
```bash
cd simulator
python -m simulator --scenario normal --buses 5
# Or specific demo:
python -m simulator --demo palakkad
```

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://user:pass@localhost:5432/paatha` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT secret key | `change_me_in_production` |
| `API_URL` (Mobile) | Backend API base URL | `http://localhost:8000` |

## API Documentation
FastAPI auto-docs at `/docs` (Swagger) and `/redoc` (ReDoc).

Key endpoints:
- `GET /api/buses/live`: List active buses
- `GET /api/stops`: List stops
- `POST /api/journeys/start`: Start a journey
- `POST /api/journeys/{id}/telemetry`: Send tracking data
- `WS /ws/buses`: Real-time bus updates

## Simulation Scenarios

| Scenario | Description |
|---|---|
| `normal` | Buses following route normally |
| `traffic` | Buses encountering delays |
| `incident` | Bus stopped for extended period |
| `outlier` | Devices reporting bad GPS data |
| `sparse` | Few passengers reporting data |
| `dense` | Many passengers on the same bus |
| `exit` | Passengers exiting at stops |
| `diverged` | Passenger tracking while off-route |
| `ghost` | Stale data timeout test |
| `palakkad` | Palakkad specific demo |
| `full` | All scenarios combined |

## Demo Flow
1. Open mobile app.
2. View map with active stops.
3. Start Palakkad simulation (`python -m simulator --demo palakkad`).
4. Watch buses appear in real-time.
5. Tap a bus to see confidence, ETA, and crowd level.
6. Simulate boarding a bus.
7. Observe sensor fusion combining data.
8. Inject outlier GPS data to show rejection algorithm.
9. Simulate traffic to show automatic delay state change.
10. Trigger a bus stop arrival to test geofencing.
11. Disembark bus and walk away to test exit detection.

## Testing
```bash
cd backend
pytest tests/ -v
pytest tests/ --cov=app
```

## Privacy & Data
- Anonymous session IDs.
- No individual location exposure.
- Configurable data retention.
- Privacy-by-design.

## Known Limitations (V1)
- No official KSRTC GPS integration (planned for V2).
- Background GPS may be restricted by mobile OS.
- ETA accuracy improves with more contributors.
- Demo data used for development.
- No payment/ticketing functionality.

## Roadmap

### V1 (Current) - Student MVP
Hardware-free crowdsourced tracking proof-of-concept.

### V2 (Future) - KSRTC Integration
- Official VTMS/GPS.
- LoRa stop detection.
- Smart bus stops.
- Government admin portal.

### V3 (Vision) - Statewide Platform
Intelligent public transport platform for Kerala.

## Contributing
Please see `CONTRIBUTING.md` for details.

## License
MIT License

## Acknowledgments
- KSRTC EDP for reference schedule data
- OpenStreetMap contributors
- Kerala State Road Transport Corporation
