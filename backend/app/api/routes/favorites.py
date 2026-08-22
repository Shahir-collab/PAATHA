from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.favorite import Favorite

router = APIRouter()

@router.get("/")
async def get_favorites(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's favorites."""
    result = await db.execute(select(Favorite).where(Favorite.user_id == user.id))
    return result.scalars().all()

@router.post("/")
async def add_favorite(
    data: dict, # Schema goes here
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Add favorite. Prevent duplicates."""
    result = await db.execute(
        select(Favorite)
        .where(Favorite.user_id == user.id)
        .where(Favorite.item_id == data.get("item_id"))
        .where(Favorite.item_type == data.get("item_type"))
    )
    if result.scalars().first():
        return {"status": "exists"}
        
    fav = Favorite(
        id=uuid.uuid4(),
        user_id=user.id,
        item_id=data.get("item_id"),
        item_type=data.get("item_type"),
        name=data.get("name")
    )
    db.add(fav)
    await db.commit()
    return {"status": "created"}

@router.delete("/{favorite_id}")
async def remove_favorite(
    favorite_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Remove favorite."""
    result = await db.execute(
        select(Favorite)
        .where(Favorite.id == favorite_id)
        .where(Favorite.user_id == user.id)
    )
    fav = result.scalars().first()
    if not fav:
        raise HTTPException(status_code=404, detail="Favorite not found")
        
    await db.delete(fav)
    await db.commit()
    return {"status": "deleted"}
