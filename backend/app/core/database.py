import logging
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from .config import settings

logger = logging.getLogger(__name__)

engine_kwargs = {"echo": False}
if settings.DATABASE_URL.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs["pool_pre_ping"] = True
    engine_kwargs["pool_size"] = 10
    engine_kwargs["max_overflow"] = 20

engine = create_async_engine(settings.DATABASE_URL, **engine_kwargs)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
Base = declarative_base()

_postgis_available: bool | None = None


async def detect_postgis(session_or_conn=None) -> bool:
    """Detect whether PostGIS extension is active on the database."""
    global _postgis_available
    if settings.ENABLE_POSTGIS.lower() == "false":
        _postgis_available = False
        return False
    if settings.DATABASE_URL.startswith("sqlite"):
        _postgis_available = False
        return False
    if _postgis_available is not None and session_or_conn is None:
        return _postgis_available
    try:
        if session_or_conn is not None:
            res = await session_or_conn.execute(
                text("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'postgis')")
            )
            _postgis_available = bool(res.scalar())
        else:
            async with engine.connect() as conn:
                res = await conn.execute(
                    text("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'postgis')")
                )
                _postgis_available = bool(res.scalar())
    except Exception as exc:
        logger.debug("PostGIS detection failed, using portable SQL spatial mode: %s", exc)
        _postgis_available = False
    return _postgis_available


def is_postgis_enabled() -> bool:
    return bool(_postgis_available)


async def get_db():
    async with async_session_maker() as session:
        yield session


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await detect_postgis(conn)


async def close_db():
    await engine.dispose()
