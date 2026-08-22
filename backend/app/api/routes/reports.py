from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user
from app.utils.geo import haversine_distance
from app.models.report import IncidentReport
from app.models.user import User

router = APIRouter()

@router.post("/")
async def submit_report(
    data: dict, # Schema would go here
    user: User = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db)
):
    """Submit incident report."""
    # Find similar nearby reports
    time_threshold = datetime.utcnow() - timedelta(minutes=30)
    result = await db.execute(
        select(IncidentReport)
        .where(IncidentReport.report_type == data.get("report_type"))
        .where(IncidentReport.created_at >= time_threshold)
        .where(IncidentReport.status == "ACTIVE")
    )
    recent_reports = result.scalars().all()
    
    for report in recent_reports:
        if report.lat and report.lon:
            dist = haversine_distance(data["lat"], data["lon"], report.lat, report.lon)
            if dist <= 0.5: # 500m
                report.verification_count += 1
                report.confidence = min(1.0, report.confidence + 0.2)
                await db.commit()
                return {"status": "verified", "report_id": report.id}
                
    # Create new report
    report = IncidentReport(
        id=uuid.uuid4(),
        report_type=data.get("report_type"),
        lat=data.get("lat"),
        lon=data.get("lon"),
        description=data.get("description"),
        status="ACTIVE",
        confidence=0.5,
        verification_count=1
    )
    db.add(report)
    await db.commit()
    
    return {"status": "created", "report_id": report.id}

@router.get("/active")
async def get_active_reports(
    lat: float,
    lon: float,
    radius_km: float = 5.0,
    db: AsyncSession = Depends(get_db)
):
    """Get active incident reports near a location."""
    result = await db.execute(select(IncidentReport).where(IncidentReport.status == "ACTIVE"))
    reports = result.scalars().all()
    
    nearby = []
    for report in reports:
        if report.lat and report.lon:
            dist = haversine_distance(lat, lon, report.lat, report.lon)
            if dist <= radius_km:
                nearby.append(report)
                
    return nearby
