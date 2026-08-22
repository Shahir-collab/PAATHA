from typing import List, Dict, Any, Optional
from app.utils.geo import haversine_distance

class GeofenceDetector:
    """Detects bus stop arrivals and departures using geofencing."""

    def check_stop_proximity(self, lat: float, lon: float, stops: List[Dict[str, Any]], 
                             route_stop_sequence: List[int]) -> Optional[Dict[str, Any]]:
        nearest = None
        min_dist = float('inf')
        
        # Optimize by checking sequence if available
        # Simple proximity for now
        for stop in stops:
            dist = haversine_distance(lat, lon, stop['lat'], stop['lon']) * 1000 # meters
            if dist <= stop.get('geofence_radius', 100):
                if dist < min_dist:
                    min_dist = dist
                    nearest = stop.copy()
                    nearest['distance_m'] = dist
                    
        return nearest

    def detect_arrival(self, lat: float, lon: float, speed: float, 
                       stop: Dict[str, Any], previous_state: str) -> bool:
        dist = haversine_distance(lat, lon, stop['lat'], stop['lon']) * 1000
        threshold_speed = 5.0
        return dist <= stop.get('geofence_radius', 100) and speed < threshold_speed and previous_state in ('MOVING', 'APPROACHING_STOP')

    def detect_departure(self, lat: float, lon: float, speed: float, 
                         stop: Dict[str, Any], previous_state: str) -> bool:
        dist = haversine_distance(lat, lon, stop['lat'], stop['lon']) * 1000
        threshold_speed = 10.0
        return dist > stop.get('geofence_radius', 100) and speed > threshold_speed and previous_state == 'ARRIVED'

    def find_nearest_stop(self, lat: float, lon: float, stops: List[Dict[str, Any]], 
                          max_distance_km: float = 1.0) -> Optional[Dict[str, Any]]:
        nearest = None
        min_dist = max_distance_km
        
        for stop in stops:
            dist = haversine_distance(lat, lon, stop['lat'], stop['lon'])
            if dist <= min_dist:
                min_dist = dist
                nearest = stop.copy()
                nearest['distance_km'] = dist
                
        return nearest
