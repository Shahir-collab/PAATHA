from datetime import datetime, timedelta
from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_optional_user
from app.models.enums import IncidentTypeEnum
from app.models.report import IncidentReport
from app.utils.geo import haversine_distance

router = APIRouter()


class ReportSubmitPayload(BaseModel):
    incident_type: str = "OTHER"
    latitude: float
    longitude: float
    description: Optional[str] = None
    virtual_bus_id: Optional[uuid.UUID] = None


@router.post("/")
async def submit_report(
    data: ReportSubmitPayload,
    user=Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    raw_type = data.incident_type.upper()
    inc_type = IncidentTypeEnum[raw_type] if raw_type in IncidentTypeEnum.__members__ else IncidentTypeEnum.OTHER
    time_threshold = datetime.utcnow() - timedelta(minutes=30)

    recent_reports = (
        await db.execute(
            select(IncidentReport).where(
                IncidentReport.incident_type == inc_type,
                IncidentReport.created_at >= time_threshold,
                IncidentReport.is_resolved == False,
            )
        )
    ).scalars().all()

    for report in recent_reports:
        if report.latitude is not None and report.longitude is not None:
            if haversine_distance(data.latitude, data.longitude, report.latitude, report.longitude) <= 0.5:
                report.verification_count += 1
                report.confidence = min(1.0, (report.confidence or 0.3) + 0.2)
                await db.commit()
                return {"status": "corroborated", "report_id": str(report.id), "label": "unverified"}

    report = IncidentReport(
        id=uuid.uuid4(),
        user_id=user.id if user else None,
        virtual_bus_id=data.virtual_bus_id,
        incident_type=inc_type,
        latitude=data.latitude,
        longitude=data.longitude,
        description=data.description,
        confidence=0.3,
        verification_count=1,
    )
    db.add(report)
    await db.commit()
    return {"status": "created", "report_id": str(report.id), "label": "unverified"}


@router.get("/active")
async def get_active_reports(
    lat: float = Query(10.8505),
    lon: float = Query(76.2711),
    radius_km: float = Query(10.0),
    db: AsyncSession = Depends(get_db),
):
    reports = (await db.execute(select(IncidentReport).where(IncidentReport.is_resolved == False))).scalars().all()
    nearby = []
    for report in reports:
        if report.latitude is not None and report.longitude is not None:
            dist = haversine_distance(lat, lon, report.latitude, report.longitude)
            if dist <= radius_km:
                nearby.append(
                    {
                        "id": str(report.id),
                        "incident_type": report.incident_type.value,
                        "description": report.description,
                        "latitude": report.latitude,
                        "longitude": report.longitude,
                        "confidence": report.confidence,
                        "verification_count": report.verification_count,
                        "label": "unverified",
                        "created_at": report.created_at.isoformat(),
                    }
                )
    return nearby
