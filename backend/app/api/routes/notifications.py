from datetime import datetime
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_pagination
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.notification import Notification

router = APIRouter()


@router.get("/")
async def get_notifications(
    unread_only: bool = Query(False),
    pagination: tuple[int, int] = Depends(get_pagination),
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    page, page_size = pagination
    query = select(Notification).where(Notification.user_id == user.id)
    if unread_only:
        query = query.where(Notification.read == False)
    rows = (
        await db.execute(
            query.order_by(Notification.sent_at.desc()).offset((page - 1) * page_size).limit(page_size)
        )
    ).scalars().all()
    return rows


@router.patch("/{notification_id}/read")
@router.post("/{notification_id}/read")
async def mark_read(
    notification_id: uuid.UUID,
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    notification = (
        await db.execute(
            select(Notification).where(Notification.id == notification_id, Notification.user_id == user.id)
        )
    ).scalars().first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    notification.read = True
    notification.read_at = datetime.utcnow()
    await db.commit()
    return {"status": "success"}


@router.post("/read-all")
async def mark_all_read(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Notification).where(Notification.user_id == user.id))).scalars().all()
    now = datetime.utcnow()
    for n in rows:
        n.read = True
        n.read_at = now
    await db.commit()
    return {"status": "success"}
