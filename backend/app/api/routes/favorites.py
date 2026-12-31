from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.favorite import Favorite

router = APIRouter()


class FavoriteCreatePayload(BaseModel):
    stop_id: Optional[uuid.UUID] = None
    route_id: Optional[uuid.UUID] = None
    service_id: Optional[uuid.UUID] = None
    label: Optional[str] = None


@router.get("/")
async def get_favorites(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Favorite).where(Favorite.user_id == user.id))).scalars().all()
    return [
        {
            "id": str(f.id),
            "stop_id": str(f.stop_id) if f.stop_id else None,
            "route_id": str(f.route_id) if f.route_id else None,
            "service_id": str(f.service_id) if f.service_id else None,
            "label": f.label,
        }
        for f in rows
    ]


@router.post("/")
async def add_favorite(
    data: FavoriteCreatePayload,
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not any([data.stop_id, data.route_id, data.service_id]):
        raise HTTPException(status_code=422, detail="One of stop_id, route_id, or service_id is required")

    exists = (
        await db.execute(
            select(Favorite).where(
                Favorite.user_id == user.id,
                Favorite.stop_id == data.stop_id,
                Favorite.route_id == data.route_id,
                Favorite.service_id == data.service_id,
            )
        )
    ).scalars().first()
    if exists:
        return {"status": "exists", "id": str(exists.id)}

    fav = Favorite(
        id=uuid.uuid4(),
        user_id=user.id,
        stop_id=data.stop_id,
        route_id=data.route_id,
        service_id=data.service_id,
        label=data.label,
    )
    db.add(fav)
    await db.commit()
    return {"status": "created", "id": str(fav.id)}


@router.delete("/{favorite_id}")
async def remove_favorite(
    favorite_id: uuid.UUID,
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    fav = (
        await db.execute(select(Favorite).where(Favorite.id == favorite_id, Favorite.user_id == user.id))
    ).scalars().first()
    if not fav:
        raise HTTPException(status_code=404, detail="Favorite not found")
    await db.delete(fav)
    await db.commit()
    return {"status": "deleted"}
