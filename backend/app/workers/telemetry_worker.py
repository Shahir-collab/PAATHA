import asyncio
import json
import logging
from app.core.redis import redis_manager
from app.core.database import get_db
from app.services.virtual_bus_engine import VirtualBusEngine
from app.core.websocket_manager import ws_manager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TelemetryWorker:
    """Consumes telemetry from Redis Stream and runs virtual bus processing."""
    
    async def run(self, redis_client, db_session_factory):
        engine = VirtualBusEngine()
        last_id = '0-0'
        
        logger.info("Starting TelemetryWorker loop...")
        while True:
            try:
                # XREAD BLOCK 5000 STREAMS telemetry_stream last_id
                messages = redis_client.xread({'telemetry_stream': last_id}, count=100, block=5000)
                if not messages:
                    continue
                    
                points = []
                for stream, msgs in messages:
                    for msg_id, data in msgs:
                        try:
                            # decode keys/values
                            decoded = {k.decode('utf-8'): v.decode('utf-8') for k, v in data.items()}
                            if 'data' in decoded:
                                point = json.loads(decoded['data'])
                                points.append(point)
                            last_id = msg_id
                        except Exception as e:
                            logger.error(f"Error parsing message {msg_id}: {e}")

                if points:
                    # In real app, we get a DB session from factory
                    updated_buses = await engine.process_telemetry_batch(points, None, redis_client)
                    for bus in updated_buses:
                        await ws_manager.broadcast(f"BUS_UPDATE: {bus['id']}")
                        
            except Exception as e:
                logger.error(f"Telemetry worker error: {e}")
                await asyncio.sleep(5)

    async def start(self):
        # Setup real connections here
        redis_client = redis_manager.get_client()
        if redis_client:
            await self.run(redis_client, get_db)
        else:
            logger.error("No redis client available for TelemetryWorker")

if __name__ == "__main__":
    asyncio.run(TelemetryWorker().start())
