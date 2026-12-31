from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.bus import VirtualBus
from app.models.stop import Stop
from app.services.spatial import compute_bounding_box
from app.utils.geo import haversine_distance

router = APIRouter()


@router.get("/buses")
async def find_nearby_buses(
    lat: float = Query(10.7867),
    lon: float = Query(76.6548),
    radius_km: float = Query(5.0, ge=0.1, le=100.0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(VirtualBus).where(VirtualBus.is_active == True))).scalars().all()
    nearby = []
    for bus in rows:
        if bus.latitude is not None and bus.longitude is not None:
            dist = haversine_distance(lat, lon, bus.latitude, bus.longitude)
            if dist <= radius_km:
                nearby.append(
                    {
                        "bus": {
                            "id": str(bus.id),
                            "display_id": bus.display_id,
                            "latitude": bus.latitude,
                            "longitude": bus.longitude,
                            "speed": bus.speed,
                            "state": bus.state.value,
                            "confidence_level": bus.confidence_level.value,
                        },
                        "distance_km": round(dist, 3),
                        "eta_minutes": max(1, int(round((dist / 30.0) * 60))),
                    }
                )
    nearby.sort(key=lambda x: x["distance_km"])
    return nearby[:limit]


@router.get("/stops")
async def find_nearby_stops(
    lat: float = Query(10.7867),
    lon: float = Query(76.6548),
    radius_km: float = Query(3.0, ge=0.1, le=100.0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    min_lat, min_lon, max_lat, max_lon = compute_bounding_box(lat, lon, radius_km)
    rows = (
        await db.execute(
            select(Stop).where(
                Stop.active == True,
                Stop.latitude.between(min_lat, max_lat),
                Stop.longitude.between(min_lon, max_lon),
            )
        )
    ).scalars().all()
    nearby = []
    for stop in rows:
        if stop.latitude is not None and stop.longitude is not None:
            dist = haversine_distance(lat, lon, stop.latitude, stop.longitude)
            if dist <= radius_km:
                nearby.append(
                    {
                        "stop": {
                            "id": str(stop.id),
                            "name": stop.name,
                            "name_ml": stop.name_ml,
                            "latitude": stop.latitude,
                            "longitude": stop.longitude,
                            "district": stop.district,
                            "stop_type": stop.stop_type,
                        },
                        "distance_km": round(dist, 3),
                    }
                )
    nearby.sort(key=lambda x: x["distance_km"])
    return nearby[:limit]
