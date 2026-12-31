"""
Spatial query helper for PAATHA.
Uses native PostGIS ST_DWithin / ST_Distance geography queries when PostGIS is enabled,
with a portable bounding-box prefilter + exact Haversine fallback for plain PostgreSQL or SQLite tests.
"""

from __future__ import annotations

import math
from typing import Any, List, Optional, Tuple

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import is_postgis_enabled
from app.models.transport_infrastructure import TransportFacility
from app.osm.deduplicator import haversine_meters


def compute_bounding_box(lat: float, lon: float, radius_km: float) -> Tuple[float, float, float, float]:
    """Return (min_lat, min_lon, max_lat, max_lon) around (lat, lon)."""
    lat_delta = radius_km / 111.32
    cos_lat = max(0.05, abs(math.cos(math.radians(lat))))
    lon_delta = radius_km / (111.32 * cos_lat)
    return (lat - lat_delta, lon - lon_delta, lat + lat_delta, lon + lon_delta)


async def find_nearby_facilities(
    db: AsyncSession,
    *,
    lat: float,
    lon: float,
    radius_km: float = 3.0,
    category: Optional[str] = None,
    district: Optional[str] = None,
    verification_status: Optional[str] = None,
    limit: int = 50,
) -> List[Tuple[TransportFacility, float]]:
    """
    Find transport facilities within `radius_km` of `(lat, lon)` ordered by ascending distance (meters).
    Uses PostGIS ST_DWithin when available, falling back to indexed BBox + Haversine calculation.
    """
    radius_m = max(10.0, radius_km * 1000.0)

    if is_postgis_enabled():
        filters = ["is_active = TRUE", "geom IS NOT NULL"]
        params: dict[str, Any] = {
            "lon": lon,
            "lat": lat,
            "radius_m": radius_m,
            "limit": limit,
        }
        if category:
            filters.append("transport_category = :category")
            params["category"] = category
        if district:
            filters.append("district = :district")
            params["district"] = district
        if verification_status:
            filters.append("verification_status = :verif")
            params["verif"] = verification_status

        where_sql = " AND ".join(filters)
        sql = text(
            f"""
            SELECT id,
                   ST_Distance(
                       geom,
                       ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography
                   ) AS dist_m
            FROM transport_facilities
            WHERE {where_sql}
              AND ST_DWithin(
                  geom,
                  ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography,
                  :radius_m
              )
            ORDER BY dist_m ASC
            LIMIT :limit
            """
        )
        rows = (await db.execute(sql, params)).all()
        if rows:
            id_to_dist = {row[0]: float(row[1]) for row in rows}
            fac_res = await db.execute(
                select(TransportFacility).where(TransportFacility.id.in_(list(id_to_dist.keys())))
            )
            facilities = fac_res.scalars().all()
            paired = [(f, round(id_to_dist[f.id], 2)) for f in facilities if f.id in id_to_dist]
            paired.sort(key=lambda pair: pair[1])
            return paired

    # Portable indexed bounding-box prefilter + exact spherical Haversine distance
    min_lat, min_lon, max_lat, max_lon = compute_bounding_box(lat, lon, radius_km)
    query = select(TransportFacility).where(
        TransportFacility.is_active == True,
        TransportFacility.latitude.between(min_lat, max_lat),
        TransportFacility.longitude.between(min_lon, max_lon),
    )
    if category:
        query = query.where(TransportFacility.transport_category == category)
    if district:
        query = query.where(TransportFacility.district == district)
    if verification_status:
        query = query.where(TransportFacility.verification_status == verification_status)

    result = await db.execute(query)
    candidates = result.scalars().all()

    matched: List[Tuple[TransportFacility, float]] = []
    for facility in candidates:
        dist_m = haversine_meters(lat, lon, facility.latitude, facility.longitude)
        if dist_m <= radius_m:
            matched.append((facility, round(dist_m, 2)))

    matched.sort(key=lambda pair: pair[1])
    return matched[:limit]
