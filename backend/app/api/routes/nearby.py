from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.utils.geo import haversine_distance
from app.models.bus import VirtualBus
from app.models.stop import Stop

router = APIRouter()

@router.get("/buses")
async def find_nearby_buses(
    lat: float = Query(10.7867, description="Latitude"),
    lon: float = Query(76.6548, description="Longitude"),
    radius_km: float = Query(5.0, description="Radius in km"),
    limit: int = Query(20, description="Max results"),
    db: AsyncSession = Depends(get_db)
):
    """Find nearby live buses."""
    try:
        result = await db.execute(select(VirtualBus).where(VirtualBus.is_active == True))
        buses = result.scalars().all()
    except Exception:
        buses = []
    
    nearby = []
    for bus in buses:
        if bus.latitude is not None and bus.longitude is not None:
            dist = haversine_distance(lat, lon, bus.latitude, bus.longitude)
            if dist <= radius_km:
                nearby.append({
                    "bus": bus,
                    "distance_km": dist,
                    "eta_minutes": (dist / 30) * 60 # Rough ETA based on 30km/h
                })
                
    nearby.sort(key=lambda x: x["distance_km"])
    return nearby[:limit]

@router.get("/stops")
async def find_nearby_stops(
    lat: float = Query(10.7867, description="Latitude"),
    lon: float = Query(76.6548, description="Longitude"),
    radius_km: float = Query(3.0, description="Radius in km"),
    limit: int = Query(20, description="Max results"),
    db: AsyncSession = Depends(get_db)
):
    """Find nearby stops."""
    try:
        result = await db.execute(select(Stop).where(Stop.active == True))
        stops = result.scalars().all()
    except Exception:
        stops = []
    
    nearby = []
    for stop in stops:
        if stop.latitude is not None and stop.longitude is not None:
            dist = haversine_distance(lat, lon, stop.latitude, stop.longitude)
            if dist <= radius_km:
                nearby.append({
                    "stop": stop,
                    "distance_km": dist
                })
                
    nearby.sort(key=lambda x: x["distance_km"])
    return nearby[:limit]

