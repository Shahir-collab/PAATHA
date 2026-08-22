from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://paatha:paatha@localhost:5432/paatha"
    REDIS_URL: str = "redis://localhost:6379/0"
    JWT_SECRET: str = "paatha-secret-key-for-local-development-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_HOURS: int = 24
    GOOGLE_MAPS_API_KEY: str = ""
    GOOGLE_ROUTES_API_KEY: str = ""
    DEMO_MODE: bool = True
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: List[str] = ["*"]
    TELEMETRY_RETENTION_DAYS: int = 7
    ADAPTIVE_SAMPLING_NORMAL: int = 30
    ADAPTIVE_SAMPLING_APPROACHING: int = 10
    ADAPTIVE_SAMPLING_EXIT: int = 5
    GEOFENCE_DEFAULT_RADIUS: float = 150.0
    VIRTUAL_BUS_MIN_CONTRIBUTORS: int = 1
    VIRTUAL_BUS_STALE_SECONDS: int = 300
    ETA_DEFAULT_DWELL_SECONDS: int = 30
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    
settings = Settings()

