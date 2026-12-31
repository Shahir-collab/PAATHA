"""
School & College Transport Module with strict Institution/Guardian RBAC isolation (SRS 5.7, BR-005, AC-08).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, record_audit_log, require_roles
from app.models.srs_domain import Operator, SchoolRiderAccess, SchoolTransportRoute

router = APIRouter(prefix="/api/v1/school", tags=["School & College Transport v1"])

INSTITUTION_ROLES = require_roles("admin", "institution_coordinator")
CHECKIN_ROLES = require_roles("admin", "institution_coordinator", "driver")


class SchoolRouteCreateRequest(BaseModel):
    institution_id: uuid.UUID
    route_name: str = Field(..., min_length=2, max_length=200)
    vehicle_id: Optional[uuid.UUID] = None
    driver_user_id: Optional[uuid.UUID] = None
    stops_json: List[dict] = Field(default_factory=list)
    schedule_time: Optional[str] = None


class RiderAccessCreateRequest(BaseModel):
    school_route_id: uuid.UUID
    guardian_user_id: uuid.UUID
    student_alias: str = Field(..., min_length=1, max_length=120)
    boarding_stop: Optional[str] = None
    parental_consent_verified: bool = True


class BoardingEventRequest(BaseModel):
    event: str = Field(..., pattern="^(boarded|dropped_off|absent)$")


@router.post("/routes/", status_code=201)
async def create_school_route(
    body: SchoolRouteCreateRequest,
    request: Request,
    current_user=Depends(INSTITUTION_ROLES),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role == "institution_coordinator" and current_user.institution_id not in (None, body.institution_id):
        raise HTTPException(status_code=403, detail="Cannot create routes for another institution")

    op = (await db.execute(select(Operator).where(Operator.id == body.institution_id))).scalars().first()
    if not op:
        raise HTTPException(status_code=404, detail="Institution operator not found")

    sr = SchoolTransportRoute(
        id=uuid.uuid4(),
        institution_id=body.institution_id,
        route_name=body.route_name,
        vehicle_id=body.vehicle_id,
        driver_user_id=body.driver_user_id,
        stops_json=body.stops_json,
        schedule_time=body.schedule_time,
    )
    db.add(sr)
    await record_audit_log(
        db,
        actor_user=current_user,
        action="school_route_created",
        resource_type="school_transport_route",
        resource_id=str(sr.id),
        details={"institution_id": str(body.institution_id), "route_name": body.route_name},
        request=request,
    )
    await db.commit()
    return {"id": str(sr.id), "route_name": sr.route_name, "institution_id": str(sr.institution_id)}


@router.get("/routes/")
async def list_authorised_school_routes(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Strictly isolated: regular passengers or unrelated users cannot view private school routes (BR-005, AC-08)."""
    if current_user.role == "admin":
        rows = (await db.execute(select(SchoolTransportRoute))).scalars().all()
    elif current_user.role == "institution_coordinator":
        q = select(SchoolTransportRoute)
        if current_user.institution_id:
            q = q.where(SchoolTransportRoute.institution_id == current_user.institution_id)
        rows = (await db.execute(q)).scalars().all()
    elif current_user.role == "driver":
        rows = (
            await db.execute(
                select(SchoolTransportRoute).where(SchoolTransportRoute.driver_user_id == current_user.id)
            )
        ).scalars().all()
    else:
        # Guardian: only routes linked to their own verified SchoolRiderAccess records
        access_rows = (
            await db.execute(
                select(SchoolRiderAccess.school_route_id).where(
                    SchoolRiderAccess.guardian_user_id == current_user.id,
                    SchoolRiderAccess.parental_consent_verified == True,
                )
            )
        ).all()
        route_ids = [r[0] for r in access_rows]
        if not route_ids:
            raise HTTPException(
                status_code=403,
                detail="Access denied: school/college transport records are restricted to authorised guardians and staff.",
            )
        rows = (
            await db.execute(select(SchoolTransportRoute).where(SchoolTransportRoute.id.in_(route_ids)))
        ).scalars().all()

    return {
        "routes": [
            {
                "id": str(r.id),
                "institution_id": str(r.institution_id),
                "route_name": r.route_name,
                "schedule_time": r.schedule_time,
                "current_trip_status": r.current_trip_status,
                "stops": r.stops_json,
            }
            for r in rows
        ]
    }


@router.post("/riders/", status_code=201)
async def assign_school_rider(
    body: RiderAccessCreateRequest,
    current_user=Depends(INSTITUTION_ROLES),
    db: AsyncSession = Depends(get_db),
):
    sr = (await db.execute(select(SchoolTransportRoute).where(SchoolTransportRoute.id == body.school_route_id))).scalars().first()
    if not sr:
        raise HTTPException(status_code=404, detail="School route not found")
    if current_user.role == "institution_coordinator" and current_user.institution_id not in (None, sr.institution_id):
        raise HTTPException(status_code=403, detail="Cannot manage riders for another institution")

    access = SchoolRiderAccess(
        id=uuid.uuid4(),
        school_route_id=sr.id,
        guardian_user_id=body.guardian_user_id,
        student_alias=body.student_alias,
        boarding_stop=body.boarding_stop,
        parental_consent_verified=body.parental_consent_verified,
    )
    db.add(access)
    await db.commit()
    return {"id": str(access.id), "school_route_id": str(sr.id), "guardian_user_id": str(body.guardian_user_id)}


@router.post("/trips/{rider_access_id}/event/")
async def record_boarding_event(
    rider_access_id: uuid.UUID,
    body: BoardingEventRequest,
    current_user=Depends(CHECKIN_ROLES),
    db: AsyncSession = Depends(get_db),
):
    access = (await db.execute(select(SchoolRiderAccess).where(SchoolRiderAccess.id == rider_access_id))).scalars().first()
    if not access:
        raise HTTPException(status_code=404, detail="Rider assignment not found")
    access.last_boarding_event = body.event
    access.last_event_at = datetime.now(timezone.utc)
    await db.commit()
    return {"id": str(access.id), "event": body.event, "timestamp": access.last_event_at.isoformat()}


@router.get("/guardian/my-children/")
async def guardian_view_my_children(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(SchoolRiderAccess).where(
                SchoolRiderAccess.guardian_user_id == current_user.id,
                SchoolRiderAccess.parental_consent_verified == True,
            )
        )
    ).scalars().all()
    return {
        "riders": [
            {
                "id": str(r.id),
                "school_route_id": str(r.school_route_id),
                "student_alias": r.student_alias,
                "boarding_stop": r.boarding_stop,
                "last_boarding_event": r.last_boarding_event,
                "last_event_at": r.last_event_at.isoformat() if r.last_event_at else None,
            }
            for r in rows
        ]
    }
