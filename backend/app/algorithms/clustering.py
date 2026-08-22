import math
from typing import List, Dict, Any

class VirtualBusCluster:
    """Clusters passenger telemetry into virtual buses using spatial-velocity-heading proximity."""

    def cluster_passengers(self, telemetry_points: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        clusters = []
        eps_spatial = 150.0  # meters
        eps_speed = 15.0     # km/h
        eps_heading = 45.0   # degrees

        # Sort points by timestamp (most recent first)
        sorted_points = sorted(telemetry_points, key=lambda x: x.get('timestamp', 0), reverse=True)

        for pt in sorted_points:
            assigned = False
            for cluster in clusters:
                from app.utils.geo import haversine_distance
                dist = haversine_distance(pt['lat'], pt['lon'], cluster['center_lat'], cluster['center_lon'])
                
                speed_diff = abs(pt['speed'] - cluster['avg_speed'])
                heading_diff = self._heading_diff(pt['heading'], cluster['avg_heading'])

                if dist <= eps_spatial and speed_diff <= eps_speed and heading_diff <= eps_heading:
                    cluster['sessions'].append(pt)
                    # Recompute center
                    new_center = self._compute_cluster_center(cluster['sessions'])
                    cluster.update(new_center)
                    cluster['contributor_count'] = len(cluster['sessions'])
                    assigned = True
                    break
            
            if not assigned:
                clusters.append({
                    'center_lat': pt['lat'],
                    'center_lon': pt['lon'],
                    'avg_speed': pt['speed'],
                    'avg_heading': pt['heading'],
                    'sessions': [pt],
                    'contributor_count': 1
                })

        return clusters

    def _heading_diff(self, h1: float, h2: float) -> float:
        """Angular difference handling 360 wraparound."""
        diff = abs(h1 - h2) % 360
        return diff if diff <= 180 else 360 - diff

    def _compute_cluster_center(self, points: List[Dict[str, Any]]) -> Dict[str, float]:
        """Weighted center by GPS accuracy (lower accuracy = lower weight)."""
        sum_lat, sum_lon, sum_speed, sum_weight = 0.0, 0.0, 0.0, 0.0
        sum_sin, sum_cos = 0.0, 0.0

        for pt in points:
            acc = pt.get('accuracy', 10.0)
            weight = 1.0 / (acc if acc > 0 else 1.0)

            sum_lat += pt['lat'] * weight
            sum_lon += pt['lon'] * weight
            sum_speed += pt['speed'] * weight
            sum_weight += weight

            rad = math.radians(pt['heading'])
            sum_sin += math.sin(rad) * weight
            sum_cos += math.cos(rad) * weight

        if sum_weight == 0:
            return {}

        avg_lat = sum_lat / sum_weight
        avg_lon = sum_lon / sum_weight
        avg_speed = sum_speed / sum_weight
        
        avg_heading = math.degrees(math.atan2(sum_sin, sum_cos)) % 360

        return {
            'center_lat': avg_lat,
            'center_lon': avg_lon,
            'avg_speed': avg_speed,
            'avg_heading': avg_heading
        }
