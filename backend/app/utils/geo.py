import math
from typing import Tuple, List

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points in kilometers."""
    R = 6371.0
    
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad
    
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

def bearing(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate initial bearing from point 1 to point 2 in degrees."""
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    
    diff_long = math.radians(lon2 - lon1)
    
    x = math.sin(diff_long) * math.cos(lat2_rad)
    y = math.cos(lat1_rad) * math.sin(lat2_rad) - (math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(diff_long))
    
    initial_bearing = math.atan2(x, y)
    initial_bearing = math.degrees(initial_bearing)
    compass_bearing = (initial_bearing + 360) % 360
    
    return compass_bearing

def point_in_geofence(lat: float, lon: float, center_lat: float, center_lon: float, radius_m: float) -> bool:
    """Check if point is within circular geofence."""
    dist_km = haversine_distance(lat, lon, center_lat, center_lon)
    return (dist_km * 1000) <= radius_m

def point_to_line_distance(lat: float, lon: float, line_coords: List[Tuple[float, float]]) -> float:
    """Calculate minimum distance from point to polyline in kilometers."""
    if not line_coords:
        return float('inf')
        
    min_dist = float('inf')
    for i in range(len(line_coords) - 1):
        lat1, lon1 = line_coords[i]
        lat2, lon2 = line_coords[i+1]
        
        # Simple point to line segment calculation (approximate for small distances)
        dist = min(_point_to_segment_distance(lat, lon, lat1, lon1, lat2, lon2), min_dist)
        min_dist = dist
        
    return min_dist

def _point_to_segment_distance(px: float, py: float, lx1: float, ly1: float, lx2: float, ly2: float) -> float:
    """Helper for segment distance in km using cosine-adjusted local projection."""
    cos_lat = math.cos(math.radians((lx1 + lx2) / 2.0))
    dx = (lx2 - lx1)
    dy = (ly2 - ly1) * cos_lat
    line_len_sq = dx * dx + dy * dy
    if line_len_sq == 0:
        return haversine_distance(px, py, lx1, ly1)

    t = max(0.0, min(1.0, (((px - lx1) * dx) + ((py - ly1) * cos_lat * dy)) / line_len_sq))
    proj_x = lx1 + t * (lx2 - lx1)
    proj_y = ly1 + t * (ly2 - ly1)
    return haversine_distance(px, py, proj_x, proj_y)

def interpolate_along_line(line_coords: List[Tuple[float, float]], fraction: float) -> Tuple[float, float]:
    """Get point at fraction (0.0 to 1.0) along line."""
    if not line_coords:
        return (0.0, 0.0)
    if fraction <= 0.0:
        return line_coords[0]
    if fraction >= 1.0:
        return line_coords[-1]
        
    # Calculate total length
    total_len = sum(haversine_distance(line_coords[i][0], line_coords[i][1], line_coords[i+1][0], line_coords[i+1][1]) 
                   for i in range(len(line_coords)-1))
                   
    target_dist = total_len * fraction
    curr_dist = 0.0
    
    for i in range(len(line_coords)-1):
        seg_dist = haversine_distance(line_coords[i][0], line_coords[i][1], line_coords[i+1][0], line_coords[i+1][1])
        if curr_dist + seg_dist >= target_dist:
            if seg_dist == 0:
                return line_coords[i]
            # Interpolate on this segment
            seg_fraction = (target_dist - curr_dist) / seg_dist
            lat1, lon1 = line_coords[i]
            lat2, lon2 = line_coords[i+1]
            return (lat1 + (lat2 - lat1) * seg_fraction, lon1 + (lon2 - lon1) * seg_fraction)
        curr_dist += seg_dist
        
    return line_coords[-1]
