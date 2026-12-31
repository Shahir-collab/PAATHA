from datetime import datetime
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import get_redis
from app.core.security import get_current_user, get_optional_user
from app.models.journey import Journey, TelemetryPoint

router = APIRouter()


class JourneyStartPayload(BaseModel):
    session_id: Optional[str] = None
    origin_stop_id: Optional[uuid.UUID] = None
    destination_stop_id: Optional[uuid.UUID] = None


class TelemetryPayload(BaseModel):
    latitude: float
    longitude: float
    speed: Optional[float] = None
    heading: Optional[float] = None
    accuracy: Optional[float] = None
    timestamp: Optional[datetime] = None


class TelemetryBatchPayload(BaseModel):
    points: List[TelemetryPayload]


class JourneyEndPayload(BaseModel):
    reason: Optional[str] = None
    exit_method: Optional[str] = "manual"


@router.post("/start")
async def start_journey(
    data: JourneyStartPayload,
    user=Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    session_id = data.session_id or str(uuid.uuid4())
    journey = Journey(
        id=uuid.uuid4(),
        user_id=user.id if user else None,
        session_id=session_id,
        origin_stop_id=data.origin_stop_id,
        destination_stop_id=data.destination_stop_id,
        status="ACTIVE",
        started_at=datetime.utcnow(),
    )
    db.add(journey)
    await db.commit()
    return {"journey_id": str(journey.id), "session_id": session_id, "status": "ACTIVE"}


@router.get("/active")
async def get_active_journeys(
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(Journey).where(Journey.user_id == user.id, Journey.status == "ACTIVE")
        )
    ).scalars().all()
    return rows


@router.post("/{journey_id}/telemetry")
async def submit_telemetry(
    journey_id: uuid.UUID,
    data: TelemetryPayload,
    redis=Depends(get_redis),
    db: AsyncSession = Depends(get_db),
):
    journey = (await db.execute(select(Journey).where(Journey.id == journey_id))).scalars().first()
    if not journey:
        raise HTTPException(status_code=404, detail="Journey not found")

    ts = data.timestamp or datetime.utcnow()
    db.add(
        TelemetryPoint(
            id=uuid.uuid4(),
            session_id=journey.session_id,
            journey_id=journey.id,
            latitude=data.latitude,
            longitude=data.longitude,
            speed=data.speed,
            heading=data.heading,
            accuracy=data.accuracy,
            timestamp=ts.replace(tzinfo=None) if ts.tzinfo else ts,
        )
    )
    await db.commit()

    if redis:
        try:
            await redis.xadd(
                "telemetry_stream",
                {
                    "journey_id": str(journey_id),
                    "lat": str(data.latitude),
                    "lon": str(data.longitude),
                    "timestamp": ts.isoformat(),
                },
            )
        except Exception:
            pass
    return {"status": "accepted"}


@router.post("/{journey_id}/telemetry/batch")
async def submit_telemetry_batch(
    journey_id: uuid.UUID,
    data: TelemetryBatchPayload,
    db: AsyncSession = Depends(get_db),
):
    journey = (await db.execute(select(Journey).where(Journey.id == journey_id))).scalars().first()
    if not journey:
        raise HTTPException(status_code=404, detail="Journey not found")

    for pt in data.points:
        ts = pt.timestamp or datetime.utcnow()
        db.add(
            TelemetryPoint(
                id=uuid.uuid4(),
                session_id=journey.session_id,
                journey_id=journey.id,
                latitude=pt.latitude,
                longitude=pt.longitude,
                speed=pt.speed,
                heading=pt.heading,
                accuracy=pt.accuracy,
                timestamp=ts.replace(tzinfo=None) if ts.tzinfo else ts,
            )
        )
    await db.commit()
    return {"status": "accepted", "count": len(data.points)}


@router.post("/{journey_id}/end")
async def end_journey(
    journey_id: uuid.UUID,
    data: JourneyEndPayload,
    db: AsyncSession = Depends(get_db),
):
    journey = (await db.execute(select(Journey).where(Journey.id == journey_id))).scalars().first()
    if not journey:
        raise HTTPException(status_code=404, detail="Journey not found")
    journey.status = "COMPLETED"
    journey.ended_at = datetime.utcnow()
    journey.exit_method = data.exit_method or data.reason or "manual"
    await db.commit()
    return {"status": "ended", "journey_id": str(journey.id)}


@router.get("/{journey_id}")
async def get_journey(journey_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    journey = (await db.execute(select(Journey).where(Journey.id == journey_id))).scalars().first()
    if not journey:
        raise HTTPException(status_code=404, detail="Journey not found")
    return journey
