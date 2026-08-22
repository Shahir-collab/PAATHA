import asyncio
import logging
from app.core.database import get_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CleanupWorker:
    """Periodically cleans up stale data: old telemetry, expired events, etc."""
    
    async def run(self, db_session_factory):
        logger.info("Starting CleanupWorker loop...")
        while True:
            try:
                # 1. Delete old telemetry
                # 2. Mark resolved incidents
                # 3. Clean up events
                # 4. Archive old journeys
                await asyncio.sleep(3600) # Every hour
            except Exception as e:
                logger.error(f"Cleanup worker error: {e}")
                await asyncio.sleep(60)

    async def start(self):
        await self.run(get_db)

if __name__ == "__main__":
    asyncio.run(CleanupWorker().start())
