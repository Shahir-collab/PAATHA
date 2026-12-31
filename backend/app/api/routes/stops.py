from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_pagination
from app.core.database import get_db
from app.models.service import Service
from app.models.stop import Stop

router = APIRouter()


def _stop_dict(s: Stop) -> dict:
    return {
        "id": str(s.id),
        "name": s.name,
        "name_ml": s.name_ml,
        "stop_code": s.stop_code,
        "latitude": s.latitude,
        "longitude": s.longitude,
        "district": s.district,
        "landmark": s.landmark,
        "stop_type": s.stop_type,
        "wheelchair_boarding": s.wheelchair_boarding,
        "source": s.source,
        "active": s.active,
    }


@router.get("/")
async def list_stops(
    district: Optional[str] = None,
    active: Optional[bool] = None,
    search: Optional[str] = None,
    pagination: tuple[int, int] = Depends(get_pagination),
    db: AsyncSession = Depends(get_db),
):
    page, page_size = pagination
    query = select(Stop)
    if district:
        query = query.where(Stop.district == district)
    if active is not None:
        query = query.where(Stop.active == active)
    if search:
        query = query.where(or_(Stop.name.ilike(f"%{search}%"), Stop.name_ml.ilike(f"%{search}%")))

    query = query.order_by(Stop.name.asc()).offset((page - 1) * page_size).limit(page_size)
    rows = (await db.execute(query)).scalars().all()
    return [_stop_dict(s) for s in rows]


@router.get("/{stop_id}")
async def get_stop(stop_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    stop = (await db.execute(select(Stop).where(Stop.id == stop_id))).scalars().first()
    if not stop:
        raise HTTPException(status_code=404, detail="Stop not found")

    token = (stop.name or "").split()[0] if stop.name else ""
    upcoming = []
    if token:
        svcs = (
            await db.execute(
                select(Service)
                .where(Service.active == True, or_(Service.origin.ilike(f"%{token}%"), Service.via_text.ilike(f"%{token}%")))
                .limit(10)
            )
        ).scalars().all()
        upcoming = [
            {
                "id": str(sv.id),
                "service_name": sv.service_name,
                "bus_type": sv.bus_type.value,
                "origin": sv.origin,
                "destination": sv.destination,
                "departure_time": sv.departure_time.strftime("%H:%M") if sv.departure_time else None,
                "data_source": sv.data_source.value,
            }
            for sv in svcs
        ]
    return {"stop": _stop_dict(stop), "upcoming_buses": upcoming}


@router.get("/{stop_id}/buses")
async def get_stop_buses(stop_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    detail = await get_stop(stop_id, db)
    return detail["upcoming_buses"]
