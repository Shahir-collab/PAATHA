from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
import uuid

from app.core.database import get_db
from app.api.deps import get_pagination
from app.models.route import Route, RouteStop
from app.models.bus import VirtualBus

router = APIRouter()

@router.get("/")
async def list_routes(
    origin: Optional[str] = None,
    destination: Optional[str] = None,
    pagination: tuple[int, int] = Depends(get_pagination),
    db: AsyncSession = Depends(get_db)
):
    """List all routes."""
    page, page_size = pagination
    query = select(Route)
    
    if origin:
        query = query.where(Route.origin.ilike(f"%{origin}%"))
    if destination:
        query = query.where(Route.destination.ilike(f"%{destination}%"))
        
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/{route_id}")
async def get_route(route_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Get route with stops (ordered by sequence) and geometry."""
    result = await db.execute(select(Route).where(Route.id == route_id))
    route = result.scalars().first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
        
    stops_result = await db.execute(
        select(RouteStop)
        .where(RouteStop.route_id == route_id)
        .order_by(RouteStop.sequence)
    )
    stops = stops_result.scalars().all()
    
    return {"route": route, "stops": stops}

@router.get("/{route_id}/buses")
async def get_route_buses(route_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Get live buses on this route."""
    result = await db.execute(
        select(VirtualBus)
        .where(VirtualBus.route_id == route_id)
        .where(VirtualBus.is_active == True)
    )
    return result.scalars().all()
