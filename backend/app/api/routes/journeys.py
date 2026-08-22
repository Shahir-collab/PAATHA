from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
import json
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user
from app.core.redis import get_redis
from app.models.user import User
from app.models.journey import Journey, TelemetryPoint
from app.schemas.journey import JourneyStart, TelemetrySubmit, JourneyEnd

router = APIRouter()

@router.post("/start")
async def start_journey(
    data: JourneyStart,
    user: User = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db)
):
    """Start a new journey."""
    session_id = data.session_id or str(uuid.uuid4())
    
    journey = Journey(
        id=uuid.uuid4(),
        user_id=user.id if user else None,
        session_id=session_id,
        status="ACTIVE",
        started_at=datetime.utcnow()
    )
    db.add(journey)
    await db.commit()
    
    return {"journey_id": journey.id, "session_id": session_id}

@router.post("/{journey_id}/telemetry")
async def submit_telemetry(
    journey_id: uuid.UUID,
    data: TelemetrySubmit,
    redis = Depends(get_redis),
    db: AsyncSession = Depends(get_db)
):
    """Accept telemetry data."""
    # Basic validation and storage
    if redis:
        # Push to stream
        payload = {
            "journey_id": str(journey_id),
            "lat": str(data.lat),
            "lon": str(data.lon),
            "timestamp": data.timestamp.isoformat()
        }
        await redis.xadd("telemetry_stream", payload)
        
    return {"status": "accepted"}

@router.post("/{journey_id}/end")
async def end_journey(
    journey_id: uuid.UUID,
    data: JourneyEnd,
    db: AsyncSession = Depends(get_db)
):
    """End journey."""
    result = await db.execute(select(Journey).where(Journey.id == journey_id))
    journey = result.scalars().first()
    if not journey:
        raise HTTPException(status_code=404, detail="Journey not found")
        
    journey.status = "COMPLETED"
    journey.ended_at = datetime.utcnow()
    journey.exit_method = data.exit_method
    await db.commit()
    
    return {"status": "ended"}

@router.get("/{journey_id}")
async def get_journey(journey_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Get journey details."""
    result = await db.execute(select(Journey).where(Journey.id == journey_id))
    journey = result.scalars().first()
    if not journey:
        raise HTTPException(status_code=404, detail="Journey not found")
    return journey

@router.get("/active")
async def get_active_journeys(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's active journeys."""
    result = await db.execute(
        select(Journey)
        .where(Journey.user_id == user.id)
        .where(Journey.status == "ACTIVE")
    )
    return result.scalars().all()
