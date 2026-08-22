"""
PAATHA API — Crowdsourced Real-Time Bus Tracking for Kerala
Main FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .core.config import settings
from .core.database import init_db, close_db
from .core.redis import redis_manager

# Import all API routers
from .api.routes.auth import router as auth_router
from .api.routes.buses import router as buses_router
from .api.routes.routes_ import router as routes_router
from .api.routes.stops import router as stops_router
from .api.routes.nearby import router as nearby_router
from .api.routes.search import router as search_router
from .api.routes.journeys import router as journeys_router
from .api.routes.reports import router as reports_router
from .api.routes.notifications import router as notifications_router
from .api.routes.favorites import router as favorites_router
from .api.routes.stats import router as stats_router
from .api.routes.websocket_router import router as websocket_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: connect to database and Redis on startup, cleanup on shutdown."""
    import logging
    logger = logging.getLogger("uvicorn.error")
    try:
        await init_db()
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.warning(f"Database connection warning (ensure PostgreSQL is running if using live DB): {e}")

    try:
        await redis_manager.connect()
        logger.info("Redis connected successfully.")
    except Exception as e:
        logger.warning(f"Redis connection warning (ensure Redis is running for live telemetry stream): {e}")

    yield

    try:
        await close_db()
    except Exception:
        pass
    try:
        await redis_manager.disconnect()
    except Exception:
        pass



app = FastAPI(
    title="PAATHA API",
    description="Crowdsourced Real-Time Bus Tracking API for Kerala.\n\n"
                "A hardware-free crowdsourced public transport intelligence platform "
                "that uses passenger smartphones as distributed sensing devices.",
    version="1.0.0",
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

# Mount all API routers
app.include_router(auth_router)
app.include_router(buses_router)
app.include_router(routes_router)
app.include_router(stops_router)
app.include_router(nearby_router)
app.include_router(search_router)
app.include_router(journeys_router)
app.include_router(reports_router)
app.include_router(notifications_router)
app.include_router(favorites_router)
app.include_router(stats_router)
app.include_router(websocket_router)


@app.get("/api/health", tags=["health"])
async def health():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "PAATHA API",
        "version": "1.0.0",
        "demo_mode": settings.DEMO_MODE,
    }


@app.get("/", tags=["health"])
async def root():
    """Root endpoint — API information."""
    return {
        "name": "PAATHA API",
        "tagline": "Your Bus. Your Journey. Live.",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }
