import asyncio
import logging
from app.core.redis import redis_manager
from app.core.database import get_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BusStateWorker:
    """Periodically evaluates bus states, detects incidents, manages virtual bus lifecycle."""
    
    async def run(self, redis_client, db_session_factory):
        logger.info("Starting BusStateWorker loop...")
        while True:
            try:
                # 1. Get all active buses from Redis
                # 2. Check stale
                # 3. Traffic classification
                # 4. Clean up
                await asyncio.sleep(10)
            except Exception as e:
                logger.error(f"Bus state worker error: {e}")
                await asyncio.sleep(5)

    async def start(self):
        redis_client = redis_manager.get_client()
        if redis_client:
            await self.run(redis_client, get_db)
        else:
            logger.error("No redis client available for BusStateWorker")

if __name__ == "__main__":
    asyncio.run(BusStateWorker().start())
