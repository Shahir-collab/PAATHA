import math
from datetime import datetime, timezone
from typing import List, Dict, Any

class SensorFusion:
    """Combines multiple GPS observations into a single estimated position using weighted fusion."""

    def fuse_positions(self, observations: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not observations:
            return {}
            
        filtered_obs = self.reject_outliers(observations)
        
        sum_lat, sum_lon, sum_speed = 0.0, 0.0, 0.0
        sum_accuracy, sum_weight = 0.0, 0.0
        headings = []
        weights = []
        
        now = datetime.now(timezone.utc)
        
        for obs in filtered_obs:
            acc = obs.get('accuracy', 10.0)
            if acc <= 0: acc = 1.0
            
            ts = obs.get('timestamp', now)
            freshness = self._freshness_weight(ts, now)
            
            weight = (1.0 / acc) * freshness
            
            sum_lat += obs['lat'] * weight
            sum_lon += obs['lon'] * weight
            sum_speed += obs.get('speed', 0.0) * weight
            sum_accuracy += acc * weight
            sum_weight += weight
            
            headings.append(obs.get('heading', 0.0))
            weights.append(weight)

        if sum_weight == 0:
            return {}

        avg_heading = self._circular_mean(headings, weights)
        
        return {
            'lat': sum_lat / sum_weight,
            'lon': sum_lon / sum_weight,
            'speed': sum_speed / sum_weight,
            'heading': avg_heading,
            'accuracy': sum_accuracy / sum_weight,
            'freshness': sum_weight / len(filtered_obs),
            'weight_sum': sum_weight
        }

    def reject_outliers(self, observations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if len(observations) <= 2:
            return observations
            
        lats = [obs['lat'] for obs in observations]
        lons = [obs['lon'] for obs in observations]
        
        import statistics
        med_lat = statistics.median(lats)
        med_lon = statistics.median(lons)
        
        mad_lat = statistics.median([abs(lat - med_lat) for lat in lats])
        mad_lon = statistics.median([abs(lon - med_lon) for lon in lons])
        
        filtered = []
        for obs in observations:
            if mad_lat > 0 and abs(obs['lat'] - med_lat) > 2 * mad_lat:
                continue
            if mad_lon > 0 and abs(obs['lon'] - med_lon) > 2 * mad_lon:
                continue
            filtered.append(obs)
            
        return filtered if filtered else observations

    def _freshness_weight(self, timestamp: datetime, now: datetime, half_life_seconds: int = 60) -> float:
        age = (now - timestamp).total_seconds()
        if age < 0: age = 0
        return math.exp(-age / half_life_seconds)

    def _circular_mean(self, angles: List[float], weights: List[float]) -> float:
        sum_sin, sum_cos = 0.0, 0.0
        for angle, weight in zip(angles, weights):
            rad = math.radians(angle)
            sum_sin += math.sin(rad) * weight
            sum_cos += math.cos(rad) * weight
        return math.degrees(math.atan2(sum_sin, sum_cos)) % 360
