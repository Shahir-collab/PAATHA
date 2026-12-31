from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_pagination
from app.core.database import get_db
from app.models.bus import VirtualBus
from app.models.route import Route, RouteStop

router = APIRouter()


@router.get("/")
async def list_routes(
    origin: Optional[str] = None,
    destination: Optional[str] = None,
    mode: Optional[str] = None,
    pagination: tuple[int, int] = Depends(get_pagination),
    db: AsyncSession = Depends(get_db),
):
    page, page_size = pagination
    query = select(Route).where(Route.active == True)
    if origin:
        query = query.where(Route.origin.ilike(f"%{origin}%"))
    if destination:
        query = query.where(Route.destination.ilike(f"%{destination}%"))
    if mode:
        query = query.where(Route.mode == mode.lower())

    rows = (await db.execute(query.order_by(Route.name.asc()).offset((page - 1) * page_size).limit(page_size))).scalars().all()
    return [
        {
            "id": str(r.id),
            "name": r.name,
            "short_name": r.short_name,
            "mode": r.mode,
            "origin": r.origin,
            "destination": r.destination,
            "via_text": r.via_text,
            "distance_km": r.distance_km,
            "base_fare_inr": r.base_fare_inr,
            "source": r.source,
        }
        for r in rows
    ]


@router.get("/{route_id}")
async def get_route(route_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    route = (await db.execute(select(Route).where(Route.id == route_id))).scalars().first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")

    stops = (
        await db.execute(
            select(RouteStop).where(RouteStop.route_id == route_id).order_by(RouteStop.sequence)
        )
    ).scalars().all()
    return {"route": route, "stops": stops}


@router.get("/{route_id}/buses")
async def get_route_buses(route_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(VirtualBus).where(VirtualBus.route_id == route_id, VirtualBus.is_active == True)
        )
    ).scalars().all()
    return rows
