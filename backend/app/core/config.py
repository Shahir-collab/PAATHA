from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database & Cache
    DATABASE_URL: str = "postgresql+asyncpg://paatha:paatha@localhost:5432/paatha"
    ENABLE_POSTGIS: str = "auto"  # auto | true | false
    REDIS_URL: str = "redis://localhost:6379/0"

    # Authentication & RBAC
    JWT_SECRET: str = "paatha-secret-key-for-local-development-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_HOURS: int = 24
    ADMIN_BOOTSTRAP_EMAIL: str = "admin@paatha.org"
    ADMIN_BOOTSTRAP_PASSWORD: str = "ChangeMeAdmin123!"

    # OpenStreetMap & Overpass API
    OSM_DATA_SOURCE_MODE: str = "overpass"  # overpass | mirror | local_extract
    OVERPASS_URL: str = "https://overpass-api.de/api/interpreter"
    OVERPASS_STATUS_URL: str = "https://overpass-api.de/api/status"
    OVERPASS_USER_AGENT: str = "PAATHA-Kerala-Transport-Platform/1.1 (+https://paatha.local)"
    OVERPASS_TIMEOUT_SECONDS: int = 45
    OVERPASS_MAX_RETRIES: int = 3
    OVERPASS_BACKOFF_BASE: float = 2.0
    OVERPASS_MIN_REQUEST_INTERVAL: float = 1.5
    OVERPASS_CACHE_TTL_SECONDS: int = 3600
    OVERPASS_CACHE_DIR: str = "../data/osm_cache"
    LOCAL_OSM_EXTRACT_PATH: str = ""

    # Geospatial boundaries & local datasets
    BOUNDARIES_DIR: str = "../data/boundaries"
    EXPORTS_DIR: str = "../data/exports"
    GTFS_DATA_DIR: str = "../../data"

    # Scheduled sync
    AUTO_SYNC_ENABLED: bool = False
    AUTO_SYNC_INTERVAL_HOURS: int = 24

    # External optional keys
    GOOGLE_MAPS_API_KEY: str = ""
    GOOGLE_ROUTES_API_KEY: str = ""

    # Platform behaviour
    DEMO_MODE: bool = False
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: List[str] = ["*"]
    TELEMETRY_RETENTION_DAYS: int = 7
    COMMUNITY_REPORT_TTL_MINUTES: int = 120
    COMMUNITY_REPORT_RATE_LIMIT_PER_HOUR: int = 10

    # Existing bus tracking settings
    ADAPTIVE_SAMPLING_NORMAL: int = 30
    ADAPTIVE_SAMPLING_APPROACHING: int = 10
    ADAPTIVE_SAMPLING_EXIT: int = 5
    GEOFENCE_DEFAULT_RADIUS: float = 150.0
    VIRTUAL_BUS_MIN_CONTRIBUTORS: int = 1
    VIRTUAL_BUS_STALE_SECONDS: int = 300
    ETA_DEFAULT_DWELL_SECONDS: int = 30

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
