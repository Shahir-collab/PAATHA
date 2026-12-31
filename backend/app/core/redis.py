import logging
import redis.asyncio as redis
from .config import settings

logger = logging.getLogger(__name__)


class RedisManager:
    def __init__(self):
        self.client = None

    async def connect(self):
        client = redis.from_url(
            settings.REDIS_URL,
            socket_connect_timeout=1.5,
            socket_timeout=1.5,
            retry_on_timeout=False,
        )
        try:
            await client.ping()
            self.client = client
            logger.info("Redis connected at %s", settings.REDIS_URL)
        except Exception as exc:
            self.client = None
            try:
                await client.aclose()
            except Exception:
                pass
            raise ConnectionError(f"Redis unreachable at {settings.REDIS_URL}: {exc}") from exc

    async def disconnect(self):
        if self.client:
            try:
                await self.client.aclose()
            except Exception:
                pass
            self.client = None

    def get_client(self):
        return self.client


redis_manager = RedisManager()


def get_redis():
    return redis_manager.get_client()
