from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
import uuid

from app.core.database import get_db
from app.core.redis import get_redis
from app.api.deps import get_pagination
from app.models.bus import BusService, VirtualBus, BusHistoryEntry
from app.schemas.bus import BusServiceResponse, VirtualBusResponse, BusHistoryResponse

router = APIRouter()

@router.get("/")
async def list_bus_services(
    bus_type: Optional[str] = None,
    origin: Optional[str] = None,
    destination: Optional[str] = None,
    active: Optional[bool] = None,
    pagination: tuple[int, int] = Depends(get_pagination),
    db: AsyncSession = Depends(get_db)
):
    """List all bus services with filters."""
    page, page_size = pagination
    query = select(BusService)
    
    if bus_type:
        query = query.where(BusService.bus_type == bus_type)
    if origin:
        query = query.where(BusService.origin.ilike(f"%{origin}%"))
    if destination:
        query = query.where(BusService.destination.ilike(f"%{destination}%"))
    if active is not None:
        query = query.where(BusService.is_active == active)
        
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    services = result.scalars().all()
    
    return services

@router.get("/live")
async def list_live_buses(
    db: AsyncSession = Depends(get_db),
    redis = Depends(get_redis)
):
    """List currently active virtual buses."""
    # First try getting from Redis
    if redis:
        keys = await redis.keys("bus_live:*")
        if keys:
            buses = []
            for key in keys:
                data = await redis.hgetall(key)
                if data:
                    buses.append(data)
            return buses
            
    # Fallback to DB
    result = await db.execute(
        select(VirtualBus).where(VirtualBus.is_active == True)
    )
    return result.scalars().all()

@router.get("/{bus_id}")
async def get_bus_details(bus_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Get virtual bus details by ID."""
    result = await db.execute(select(VirtualBus).where(VirtualBus.id == bus_id))
    bus = result.scalars().first()
    if not bus:
        raise HTTPException(status_code=404, detail="Bus not found")
    return bus

@router.get("/{bus_id}/history")
async def get_bus_history(
    bus_id: uuid.UUID, 
    minutes: int = Query(60, description="Minutes of history to fetch"),
    db: AsyncSession = Depends(get_db)
):
    """Get recent position history for a virtual bus."""
    # Determine the time threshold here if we had a datetime, simplifying for now
    result = await db.execute(
        select(BusHistoryEntry)
        .where(BusHistoryEntry.virtual_bus_id == bus_id)
        .order_by(BusHistoryEntry.recorded_at.desc())
        .limit(100)
    )
    return result.scalars().all()
