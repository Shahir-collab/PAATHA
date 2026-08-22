from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import uuid

from app.core.database import get_db
from app.api.deps import get_pagination
from app.models.stop import Stop
from app.models.bus import VirtualBus, BusService

router = APIRouter()

@router.get("/")
async def list_stops(
    district: Optional[str] = None,
    active: Optional[bool] = None,
    search: Optional[str] = None,
    pagination: tuple[int, int] = Depends(get_pagination),
    db: AsyncSession = Depends(get_db)
):
    """List all stops."""
    page, page_size = pagination
    query = select(Stop)
    
    if district:
        query = query.where(Stop.district == district)
    if active is not None:
        query = query.where(Stop.is_active == active)
    if search:
        query = query.where(Stop.name.ilike(f"%{search}%"))
        
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/{stop_id}")
async def get_stop(stop_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Get stop details with upcoming buses (both live and scheduled)."""
    result = await db.execute(select(Stop).where(Stop.id == stop_id))
    stop = result.scalars().first()
    if not stop:
        raise HTTPException(status_code=404, detail="Stop not found")
        
    return {"stop": stop, "upcoming_buses": []} # Simplified

@router.get("/{stop_id}/buses")
async def get_stop_buses(stop_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Get buses approaching/at this stop."""
    return [] # Simplified logic for now
