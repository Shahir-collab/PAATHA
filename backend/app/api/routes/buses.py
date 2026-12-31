from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_pagination
from app.core.database import get_db
from app.core.redis import get_redis
from app.models.bus import BusHistoryEntry, BusService, VirtualBus

router = APIRouter()


@router.get("/")
async def list_bus_services(
    bus_type: Optional[str] = None,
    origin: Optional[str] = None,
    destination: Optional[str] = None,
    active: Optional[bool] = None,
    pagination: tuple[int, int] = Depends(get_pagination),
    db: AsyncSession = Depends(get_db),
):
    page, page_size = pagination
    query = select(BusService)
    if bus_type:
        query = query.where(BusService.bus_type == bus_type)
    if origin:
        query = query.where(BusService.origin.ilike(f"%{origin}%"))
    if destination:
        query = query.where(BusService.destination.ilike(f"%{destination}%"))
    if active is not None:
        query = query.where(BusService.active == active)

    rows = (await db.execute(query.offset((page - 1) * page_size).limit(page_size))).scalars().all()
    return [
        {
            "id": str(s.id),
            "service_name": s.service_name,
            "bus_type": s.bus_type.value if s.bus_type else "ORDINARY",
            "origin": s.origin,
            "destination": s.destination,
            "via_text": s.via_text,
            "departure_time": s.departure_time.strftime("%H:%M") if s.departure_time else None,
            "data_source": s.data_source.value if s.data_source else "SCHEDULED",
            "active": s.active,
        }
        for s in rows
    ]


@router.get("/live")
async def list_live_buses(db: AsyncSession = Depends(get_db), redis=Depends(get_redis)):
    if redis:
        try:
            keys = await redis.keys("bus_live:*")
            if keys:
                buses = []
                for key in keys:
                    data = await redis.hgetall(key)
                    if data:
                        buses.append(data)
                return buses
        except Exception:
            pass

    rows = (await db.execute(select(VirtualBus).where(VirtualBus.is_active == True))).scalars().all()
    return [
        {
            "id": str(b.id),
            "display_id": b.display_id,
            "latitude": b.latitude,
            "longitude": b.longitude,
            "speed": b.speed,
            "heading": b.heading,
            "confidence": b.confidence,
            "confidence_level": b.confidence_level.value,
            "contributor_count": b.contributor_count,
            "state": b.state.value,
            "bus_type": b.bus_type.value,
            "data_source": b.data_source.value,
            "last_updated": b.last_updated.isoformat() if b.last_updated else None,
        }
        for b in rows
    ]


@router.get("/{bus_id}")
async def get_bus_details(bus_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    bus = (await db.execute(select(VirtualBus).where(VirtualBus.id == bus_id))).scalars().first()
    if not bus:
        raise HTTPException(status_code=404, detail="Bus not found")
    return bus


@router.get("/{bus_id}/history")
async def get_bus_history(
    bus_id: uuid.UUID,
    minutes: int = Query(60, ge=1, le=1440),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(BusHistoryEntry)
            .where(BusHistoryEntry.virtual_bus_id == bus_id)
            .order_by(BusHistoryEntry.timestamp.desc())
            .limit(100)
        )
    ).scalars().all()
    return rows
