import math
from datetime import datetime
from typing import List, Dict, Any, Tuple
from app.utils.geo import point_to_line_distance, bearing

class RouteMatcher:
    """Matches GPS observations to scheduled routes and services."""

    def match_to_route(self, lat: float, lon: float, heading: float, speed: float, 
                       routes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        results = []
        for route in routes:
            # mock distance/heading calculation
            geom = route.get('geometry', [])
            if not geom:
                continue
                
            dist_km = point_to_line_distance(lat, lon, geom)
            
            # Simple heading match
            score = 1.0 / (1.0 + dist_km)
            prob = min(1.0, max(0.0, score))
            
            results.append({
                'route_id': route['id'],
                'distance_km': dist_km,
                'heading_diff': 0.0, # Placeholder
                'score': score,
                'probability': prob
            })
            
        results.sort(key=lambda x: x['score'], reverse=True)
        return results

    def match_to_service(self, lat: float, lon: float, heading: float, speed: float, 
                         current_time: datetime, services_on_route: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        results = []
        for service in services_on_route:
            # simplified
            prob = 0.5
            results.append({
                'service_id': service['id'],
                'service_name': service.get('name', ''),
                'bus_type': service.get('bus_type', 'ORDINARY'),
                'probability': prob,
                'reason': 'Time matching heuristic'
            })
        results.sort(key=lambda x: x['probability'], reverse=True)
        return results

    def compute_route_progress(self, lat: float, lon: float, route_geometry: List[Tuple[float, float]]) -> float:
        # Simplistic fraction
        if not route_geometry:
            return 0.0
        return 0.5
