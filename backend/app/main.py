"""
PAATHA API — Kerala Unified Smart Transport Platform
Main FastAPI application entry point.
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .core.database import close_db, init_db, is_postgis_enabled
from .core.redis import redis_manager
from .osm.boundaries import boundary_manager
from .osm.pipeline import run_scheduled_kerala_sync

# Existing V1 routers
from .api.routes.auth import router as auth_router
from .api.routes.buses import router as buses_router
from .api.routes.favorites import router as favorites_router
from .api.routes.journeys import router as journeys_router
from .api.routes.nearby import router as nearby_router
from .api.routes.notifications import router as notifications_router
from .api.routes.reports import router as reports_router
from .api.routes.routes_ import router as routes_router
from .api.routes.search import router as search_router
from .api.routes.stats import router as stats_router
from .api.routes.stops import router as stops_router
from .api.routes.websocket_router import router as websocket_router

# New v1 Transport Infrastructure & SRS routers
from .api.routes.admin_osm_v1 import router as admin_osm_v1_router
from .api.routes.fleet_v1 import router as fleet_v1_router
from .api.routes.planner_v1 import router as planner_v1_router
from .api.routes.safety_v1 import router as safety_v1_router
from .api.routes.school_v1 import router as school_v1_router
from .api.routes.ticketing_v1 import router as ticketing_v1_router
from .api.routes.transport_v1 import router as transport_v1_router

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown lifecycle: DB, PostGIS detection, OSM boundaries, Redis, and optional scheduler."""
    sync_task = None
    try:
        await init_db()
        logger.info("Database initialized (PostGIS active: %s).", is_postgis_enabled())
    except Exception as exc:
        logger.warning("Database connection warning: %s", exc)

    try:
        boundary_manager.ensure_loaded()
        logger.info("Kerala OSM administrative boundaries loaded.")
    except Exception as exc:
        logger.warning("Boundary loading warning: %s", exc)

    try:
        await redis_manager.connect()
    except Exception as exc:
        logger.info("Redis optional connection unavailable (%s); continuing without Redis.", exc)

    if settings.AUTO_SYNC_ENABLED:
        sync_task = asyncio.create_task(run_scheduled_kerala_sync())
        logger.info("Scheduled Kerala OSM sync task started (every %sh).", settings.AUTO_SYNC_INTERVAL_HOURS)

    yield

    if sync_task:
        sync_task.cancel()
        try:
            await sync_task
        except asyncio.CancelledError:
            pass

    try:
        await close_db()
    except Exception:
        pass
    try:
        await redis_manager.disconnect()
    except Exception:
        pass


app = FastAPI(
    title="PAATHA API — കേരള പാത",
    description=(
        "PAATHA (പാത) Unified Smart Transport Platform API for Kerala.\n\n"
        "Includes OpenStreetMap/Overpass Transport Infrastructure Collection & Governance, "
        "Multimodal Destination-First Journey Planning, Fleet/Operator Management, "
        "Disruption & Safety Services, and Capability-Gated Ticketing."
    ),
    version="1.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount v1 Transport Infrastructure & SRS domain routers (they carry full /api/v1/... prefixes)
app.include_router(transport_v1_router)
app.include_router(admin_osm_v1_router)
app.include_router(planner_v1_router)
app.include_router(fleet_v1_router)
app.include_router(ticketing_v1_router)
app.include_router(safety_v1_router)
app.include_router(school_v1_router)

# Mount core platform & mobile client routers under /api/...
app.include_router(auth_router, prefix="/api/auth", tags=["Auth & Privacy"])
app.include_router(buses_router, prefix="/api/buses", tags=["Buses & Live Telemetry"])
app.include_router(routes_router, prefix="/api/routes", tags=["Transit Routes"])
app.include_router(stops_router, prefix="/api/stops", tags=["Transit Stops"])
app.include_router(nearby_router, prefix="/api/nearby", tags=["Nearby Discovery"])
app.include_router(search_router, prefix="/api/search", tags=["Unified Search"])
app.include_router(journeys_router, prefix="/api/journeys", tags=["Passenger Journeys & Telemetry"])
app.include_router(reports_router, prefix="/api/reports", tags=["Incident Reports"])
app.include_router(notifications_router, prefix="/api/notifications", tags=["Notifications"])
app.include_router(favorites_router, prefix="/api/favorites", tags=["Favorites"])
app.include_router(stats_router, prefix="/api/stats", tags=["Operational Stats"])
app.include_router(websocket_router, prefix="/ws", tags=["WebSockets"])


@app.get("/api/health", tags=["Health"])
async def health():
    """Platform health, spatial engine, and attribution endpoint."""
    return {
        "status": "ok",
        "service": "PAATHA API",
        "version": "1.1.0",
        "spatial_engine": "postgis" if is_postgis_enabled() else "bbox_haversine",
        "osm_data_source": settings.OSM_DATA_SOURCE_MODE,
        "attribution": "© OpenStreetMap contributors (ODbL)",
    }


@app.get("/", tags=["Health"])
async def root():
    return {
        "name": "PAATHA (പാത) API",
        "tagline": "Every Journey, One Platform.",
        "version": "1.1.0",
        "status": "running",
        "docs": "/docs",
        "transport_v1": "/api/v1/transport/facilities/",
    }
