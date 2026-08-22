import redis.asyncio as redis
from .config import settings

class RedisManager:
    def __init__(self):
        self.client = None
        
    async def connect(self):
        self.client = redis.from_url(settings.REDIS_URL)
        
    async def disconnect(self):
        if self.client:
            await self.client.close()
            
    def get_client(self):
        return self.client
        
redis_manager = RedisManager()

def get_redis():
    return redis_manager.get_client()
