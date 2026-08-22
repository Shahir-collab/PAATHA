from typing import List, Dict, Any, Optional
from app.utils.geo import haversine_distance

class ETAEngine:
    """Calculates estimated time of arrival for buses at stops."""

    def calculate_eta(self, bus_lat: float, bus_lon: float, bus_speed: float, 
                      target_stop_lat: float, target_stop_lon: float,
                      remaining_stops_count: int = 0, route_geometry: Optional[List] = None,
                      traffic_delay_minutes: int = 0, avg_dwell_seconds: int = 30) -> Dict[str, Any]:
        
        # Basic distance
        dist_km = haversine_distance(bus_lat, bus_lon, target_stop_lat, target_stop_lon) * 1.3
        
        if bus_speed > 2:
            base_time_hours = dist_km / bus_speed
        else:
            base_time_hours = dist_km / 30.0 # Urban default
            
        base_time_min = base_time_hours * 60
        dwell_time_min = (remaining_stops_count * avg_dwell_seconds) / 60.0
        
        eta_minutes = base_time_min + dwell_time_min + traffic_delay_minutes
        eta_minutes = max(1.0, eta_minutes) # Clamp minimum
        
        return {
            'eta_minutes': eta_minutes,
            'distance_km': dist_km,
            'confidence': 'MEDIUM',
            'method': 'DISTANCE_BASED'
        }

    def calculate_etas_for_route(self, bus_lat: float, bus_lon: float, bus_speed: float, 
                                 route_stops: List[Dict[str, Any]],
                                 route_geometry: Optional[List] = None) -> List[Dict[str, Any]]:
        etas = []
        for i, stop in enumerate(route_stops):
            eta = self.calculate_eta(bus_lat, bus_lon, bus_speed, stop['lat'], stop['lon'], i)
            etas.append({
                'stop_id': stop.get('id'),
                'stop_name': stop.get('name'),
                'eta_minutes': eta['eta_minutes'],
                'distance_km': eta['distance_km']
            })
        return etas

    def estimate_delay(self, scheduled_time: Any, current_time: Any, eta_minutes: float, stop_distance_km: float) -> int:
        return 0 # Simplified
