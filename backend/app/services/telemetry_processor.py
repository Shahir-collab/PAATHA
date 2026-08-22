import json
from datetime import datetime

class TelemetryProcessor:
    """Validates, filters, and queues incoming telemetry data."""

    async def process(self, session_id: str, journey_id: str, telemetry_data: dict, db_session, redis_client) -> bool:
        lat = telemetry_data.get('lat')
        lon = telemetry_data.get('lon')
        speed = telemetry_data.get('speed', 0)

        if lat is None or lon is None or not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
            return False
            
        if speed < 0 or speed > 200:
            return False

        ts = telemetry_data.get('timestamp', datetime.utcnow().isoformat())
        
        if self._is_duplicate(session_id, lat, lon, ts, redis_client):
            return False

        # Store in DB (mocked)
        # db_session.add(Telemetry(...))
        
        telemetry_data['session_id'] = session_id
        telemetry_data['journey_id'] = journey_id
        
        self._push_to_stream(redis_client, telemetry_data)
        
        return True

    def _is_duplicate(self, session_id: str, lat: float, lon: float, timestamp: str, redis_client) -> bool:
        # Check last position logic here
        return False

    def _push_to_stream(self, redis_client, data: dict):
        if redis_client:
            redis_client.xadd('telemetry_stream', {'data': json.dumps(data)})
