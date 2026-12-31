"""
Kerala Disruption Alerts, Community Reports, Trip Sharing, Regional Emergency Contacts & SOS (SRS 5.9, 5.11, 5.12, 5.14).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import secrets
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_user, get_optional_user, record_audit_log, require_roles
from app.models.srs_domain import CommunityReport, DisruptionAlert, SosAlert, TripShare

router = APIRouter(prefix="/api/v1/safety", tags=["Safety, Disruptions & Community v1"])

DISRUPTION_PUBLISH_ROLES = require_roles("admin", "operator_admin", "support", "fleet_manager")

# Verified Kerala regional emergency helpline registry (FR-093)
VERIFIED_KERALA_EMERGENCY_CONTACTS = {
    "state": "Kerala",
    "verified_source": "Government of Kerala Official Emergency Directory",
    "disclaimer": "PAATHA displays verified emergency numbers as an aid and does not dispatch emergency vehicles directly.",
    "contacts": [
        {"service": "Emergency Response Support System (Police / Fire / Rescue)", "number": "112", "verified": True},
        {"service": "Kerala Police Control Room", "number": "100", "verified": True},
        {"service": "Ambulance / Medical Emergency (Kaniv 108)", "number": "108", "verified": True},
        {"service": "Women Helpline (Pink Police / Sakhi)", "number": "1091", "verified": True},
        {"service": "Kerala MVD Road Safety / Highway Patrol", "number": "1033", "verified": True},
        {"service": "Railway Security Helpline (RPF)", "number": "139", "verified": True},
        {"service": "Kerala Disaster Management (KSDMA)", "number": "1077", "verified": True},
    ],
}


class DisruptionCreateRequest(BaseModel):
    alert_type: str = Field(
        ...,
        pattern="^(flood|landslide|ghat_closure|hartal|strike|festival_diversion|weather_warning|service_disruption)$",
    )
    title: str = Field(..., min_length=4, max_length=250)
    title_ml: Optional[str] = None
    description: str = Field(..., min_length=5)
    affected_district: Optional[str] = None
    affected_area: Optional[str] = None
    affected_route_id: Optional[uuid.UUID] = None
    source: str = Field(..., min_length=2, max_length=200)
    severity: str = Field("moderate", pattern="^(low|moderate|high|critical)$")
    expires_in_hours: int = Field(24, ge=1, le=720)


class CommunityReportCreateRequest(BaseModel):
    report_type: str = Field(
        ...,
        pattern="^(crowding|delay|breakdown|missing_stop|fare_issue|incorrect_route)$",
    )
    facility_id: Optional[uuid.UUID] = None
    route_id: Optional[uuid.UUID] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = Field(None, max_length=500)


class TripShareCreateRequest(BaseModel):
    journey_id: Optional[uuid.UUID] = None
    recipient_label: Optional[str] = Field(None, max_length=150)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    expires_in_minutes: int = Field(120, ge=5, le=720)


class SosRequest(BaseModel):
    vehicle_id: Optional[uuid.UUID] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    recipients: List[str] = Field(default_factory=list)
    consent_confirmed: bool


@router.get("/disruptions/")
async def list_active_disruptions(
    district: Optional[str] = None,
    include_expired: bool = False,
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    q = select(DisruptionAlert).where(DisruptionAlert.is_active == True)
    if not include_expired:
        q = q.where(DisruptionAlert.expires_at > now)
    if district:
        q = q.where(DisruptionAlert.affected_district == district)
    rows = (await db.execute(q.order_by(DisruptionAlert.starts_at.desc()).limit(50))).scalars().all()
    return {
        "items": [
            {
                "id": str(d.id),
                "alert_type": d.alert_type,
                "title": d.title,
                "title_ml": d.title_ml,
                "description": d.description,
                "affected_district": d.affected_district,
                "affected_area": d.affected_area,
                "source": d.source,
                "severity": d.severity,
                "starts_at": d.starts_at.isoformat(),
                "expires_at": d.expires_at.isoformat(),
            }
            for d in rows
        ]
    }


@router.post("/disruptions/", status_code=201)
async def publish_disruption_alert(
    body: DisruptionCreateRequest,
    request: Request,
    current_user=Depends(DISRUPTION_PUBLISH_ROLES),
    db: AsyncSession = Depends(get_db),
):
    """Publish flood/landslide/ghat/hartal/festival disruption with required source and expiry (FR-110, BR-011)."""
    now = datetime.now(timezone.utc)
    alert = DisruptionAlert(
        id=uuid.uuid4(),
        alert_type=body.alert_type,
        title=body.title,
        title_ml=body.title_ml,
        description=body.description,
        affected_district=body.affected_district,
        affected_area=body.affected_area,
        affected_route_id=body.affected_route_id,
        source=body.source,
        severity=body.severity,
        starts_at=now,
        expires_at=now + timedelta(hours=body.expires_in_hours),
        created_by_user_id=current_user.id,
    )
    db.add(alert)
    await record_audit_log(
        db,
        actor_user=current_user,
        action="disruption_published",
        resource_type="disruption_alert",
        resource_id=str(alert.id),
        details={"alert_type": body.alert_type, "source": body.source},
        request=request,
    )
    await db.commit()
    return {"id": str(alert.id), "source": alert.source, "expires_at": alert.expires_at.isoformat()}


@router.get("/community-reports/")
async def list_community_reports(db: AsyncSession = Depends(get_db)):
    """Return active non-expired community reports; always labelled unverified and omits reporter identity (FR-128, 11.2)."""
    now = datetime.now(timezone.utc)
    rows = (
        await db.execute(
            select(CommunityReport)
            .where(CommunityReport.status == "active", CommunityReport.expires_at > now)
            .order_by(CommunityReport.created_at.desc())
            .limit(50)
        )
    ).scalars().all()
    return {
        "items": [
            {
                "id": str(r.id),
                "report_type": r.report_type,
                "facility_id": str(r.facility_id) if r.facility_id else None,
                "route_id": str(r.route_id) if r.route_id else None,
                "latitude": r.latitude,
                "longitude": r.longitude,
                "description": r.description,
                "verification_label": "unverified",
                "corroboration_count": r.corroboration_count,
                "expires_at": r.expires_at.isoformat(),
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.post("/community-reports/", status_code=201)
async def submit_community_report(
    body: CommunityReportCreateRequest,
    current_user=Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit a rate-limited, auto-expiring community report labelled unverified (FR-128, BR-012, AC-15)."""
    now = datetime.now(timezone.utc)
    if current_user:
        one_hour_ago = now - timedelta(hours=1)
        recent_count = (
            await db.execute(
                select(func.count(CommunityReport.id)).where(
                    CommunityReport.reporter_user_id == current_user.id,
                    CommunityReport.created_at >= one_hour_ago,
                )
            )
        ).scalar() or 0
        if recent_count >= settings.COMMUNITY_REPORT_RATE_LIMIT_PER_HOUR:
            raise HTTPException(
                status_code=429,
                detail="Community report hourly rate limit exceeded; try again later.",
            )

    report = CommunityReport(
        id=uuid.uuid4(),
        report_type=body.report_type,
        facility_id=body.facility_id,
        route_id=body.route_id,
        latitude=body.latitude,
        longitude=body.longitude,
        description=body.description,
        reporter_user_id=current_user.id if current_user else None,
        verification_label="unverified",
        expires_at=now + timedelta(minutes=settings.COMMUNITY_REPORT_TTL_MINUTES),
    )
    db.add(report)
    await db.commit()
    return {
        "id": str(report.id),
        "verification_label": "unverified",
        "expires_at": report.expires_at.isoformat(),
        "note": "Community reports cannot automatically alter verified routes or fares (BR-012).",
    }


@router.post("/trip-share/", status_code=201)
async def create_trip_share(
    body: TripShareCreateRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    token = secrets.token_urlsafe(18)
    share = TripShare(
        id=uuid.uuid4(),
        token=token,
        user_id=current_user.id,
        journey_id=body.journey_id,
        recipient_label=body.recipient_label,
        last_latitude=body.latitude,
        last_longitude=body.longitude,
        last_location_at=now if (body.latitude is not None and body.longitude is not None) else None,
        expires_at=now + timedelta(minutes=body.expires_in_minutes),
        is_active=True,
    )
    db.add(share)
    await db.commit()
    return {
        "token": token,
        "share_url": f"/api/v1/safety/trip-share/{token}/",
        "expires_at": share.expires_at.isoformat(),
    }


@router.get("/trip-share/{token}/")
async def view_trip_share(token: str, db: AsyncSession = Depends(get_db)):
    """View a live trip share link; revoked or expired links strictly deny location access (AC-13)."""
    res = await db.execute(select(TripShare).where(TripShare.token == token))
    share = res.scalars().first()
    if not share:
        raise HTTPException(status_code=404, detail="Trip share link not found")
    now = datetime.now(timezone.utc)
    expires_at = share.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if not share.is_active or share.revoked_at is not None or now > expires_at:
        raise HTTPException(status_code=410, detail="Trip share link has expired or been revoked")
    return {
        "token": share.token,
        "recipient_label": share.recipient_label,
        "last_latitude": share.last_latitude,
        "last_longitude": share.last_longitude,
        "last_location_at": share.last_location_at.isoformat() if share.last_location_at else None,
        "expires_at": expires_at.isoformat(),
    }


@router.post("/trip-share/{token}/revoke/")
async def revoke_trip_share(
    token: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(TripShare).where(TripShare.token == token))
    share = res.scalars().first()
    if not share:
        raise HTTPException(status_code=404, detail="Trip share link not found")
    if share.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only the trip owner can revoke this share link")
    share.is_active = False
    share.revoked_at = datetime.now(timezone.utc)
    await db.commit()
    return {"status": "revoked", "token": token}


@router.get("/emergency-contacts/")
async def get_verified_emergency_contacts():
    """Return verified Kerala emergency helpline numbers (FR-093)."""
    return VERIFIED_KERALA_EMERGENCY_CONTACTS


@router.post("/sos/", status_code=201)
async def trigger_sos_alert(
    body: SosRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Trigger consent-gated SOS sharing only with chosen recipients and transparent payload summary (FR-091, AC-17)."""
    if not body.consent_confirmed:
        raise HTTPException(status_code=400, detail="Explicit user consent is required before sending an SOS alert")
    if not body.recipients:
        raise HTTPException(status_code=400, detail="At least one chosen contact or support recipient is required")

    shared_payload = {
        "user_name": current_user.name or "PAATHA Traveller",
        "latitude": body.latitude,
        "longitude": body.longitude,
        "vehicle_id": str(body.vehicle_id) if body.vehicle_id else None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    sos = SosAlert(
        id=uuid.uuid4(),
        user_id=current_user.id,
        vehicle_id=body.vehicle_id,
        latitude=body.latitude,
        longitude=body.longitude,
        recipients=body.recipients,
        shared_payload=shared_payload,
        consent_confirmed=True,
        status="sent_to_chosen_recipients",
    )
    db.add(sos)
    await db.commit()
    return {
        "id": str(sos.id),
        "status": sos.status,
        "recipients": body.recipients,
        "what_was_shared": shared_payload,
        "disclaimer": "Alert shared only with your chosen contacts. PAATHA does not directly dispatch emergency services.",
    }
