"""
Smart Multimodal Transit Route Planner & Low-Connectivity Stop Departure API (SRS Section 5.3, 5.13, 6).
"""

from __future__ import annotations

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.service import Service
from app.models.stop import Stop
from app.models.transport_infrastructure import TransportFacility
from app.services.journey_planner import MultimodalJourneyPlanner

router = APIRouter(prefix="/api/v1/planner", tags=["Multimodal Journey Planner v1"])
_planner = MultimodalJourneyPlanner()


class PlanJourneyRequest(BaseModel):
    origin_lat: Optional[float] = None
    origin_lon: Optional[float] = None
    origin_query: Optional[str] = None
    dest_lat: Optional[float] = None
    dest_lon: Optional[float] = None
    dest_query: Optional[str] = None
    allowed_modes: Optional[List[str]] = None
    accessible_only: bool = False
    monsoon_mode: bool = False
    night_mode: bool = False
    departure_hour: Optional[int] = None
    sort_by: str = "recommended"  # recommended | fastest | cheapest | fewest_transfers | accessible


@router.post("/plan/")
async def plan_multimodal_journey(
    body: PlanJourneyRequest,
    db: AsyncSession = Depends(get_db),
):
    """Destination-first multimodal journey planner across bus, metro, railway, ferry, and first/last-mile."""
    has_origin = (body.origin_lat is not None and body.origin_lon is not None) or bool(body.origin_query)
    has_dest = (body.dest_lat is not None and body.dest_lon is not None) or bool(body.dest_query)
    if not has_origin or not has_dest:
        raise HTTPException(
            status_code=422,
            detail="Both origin and destination (coordinates or name/query) are required.",
        )
    return await _planner.plan_journeys(
        db,
        origin_lat=body.origin_lat,
        origin_lon=body.origin_lon,
        origin_query=body.origin_query,
        dest_lat=body.dest_lat,
        dest_lon=body.dest_lon,
        dest_query=body.dest_query,
        allowed_modes=body.allowed_modes,
        accessible_only=body.accessible_only,
        monsoon_mode=body.monsoon_mode,
        night_mode=body.night_mode,
        departure_hour=body.departure_hour,
        sort_by=body.sort_by,
    )


@router.post("/replan/")
async def replan_avoiding_mode(
    body: PlanJourneyRequest,
    exclude_mode: Optional[str] = Query(None, description="Mode to exclude due to delay/cancellation"),
    db: AsyncSession = Depends(get_db),
):
    """Re-plan during an active trip when a leg is delayed, cancelled, or missed (FR-031)."""
    modes = body.allowed_modes or ["bus", "metro", "railway", "ferry", "auto", "taxi"]
    if exclude_mode:
        modes = [m for m in modes if m.lower() != exclude_mode.lower()]
    return await _planner.plan_journeys(
        db,
        origin_lat=body.origin_lat,
        origin_lon=body.origin_lon,
        origin_query=body.origin_query,
        dest_lat=body.dest_lat,
        dest_lon=body.dest_lon,
        dest_query=body.dest_query,
        allowed_modes=modes,
        accessible_only=body.accessible_only,
        monsoon_mode=body.monsoon_mode,
        night_mode=body.night_mode,
        departure_hour=body.departure_hour,
        sort_by=body.sort_by,
    )


@router.get("/sms-departures/")
async def sms_ivr_stop_departures(
    stop_code: str = Query(..., min_length=1, max_length=64),
    db: AsyncSession = Depends(get_db),
):
    """
    Low-connectivity SMS / IVR stop departure lookup by stop code (FR-121, AC-14).
    Returns verified timetable-based/live departures or guidance if stop code is unknown without guessing.
    """
    code = stop_code.strip()
    stop_res = await db.execute(
        select(Stop).where(or_(Stop.stop_code == code, Stop.gtfs_stop_id == code))
    )
    stop = stop_res.scalars().first()

    fac_res = await db.execute(
        select(TransportFacility).where(
            or_(TransportFacility.stop_code == code, TransportFacility.gtfs_stop_id == code)
        )
    )
    fac = fac_res.scalars().first()

    if not stop and not fac:
        return {
            "found": False,
            "stop_code": code,
            "sms_text": f"PAATHA: Unknown stop code '{code}'. Reply with stop name or check printed QR board at stop.",
            "departures": [],
        }

    stop_name = (stop.name if stop else None) or (fac.name if fac else code)
    district = (stop.district if stop else None) or (fac.district if fac else None)
    token = stop_name.split()[0]

    svc_res = await db.execute(
        select(Service)
        .where(
            Service.active == True,
            or_(Service.origin.ilike(f"%{token}%"), Service.via_text.ilike(f"%{token}%")),
        )
        .order_by(Service.departure_time.asc())
        .limit(5)
    )
    services = svc_res.scalars().all()
    departures = [
        {
            "service_name": s.service_name,
            "destination": s.destination,
            "departure_time": s.departure_time.strftime("%H:%M") if s.departure_time else "N/A",
            "data_status": "timetable_based" if s.data_source.value != "LIVE" else "live",
        }
        for s in services
    ]
    if departures:
        lines = [f"{d['departure_time']} {d['destination']} [{d['data_status']}]" for d in departures[:3]]
        sms_text = f"PAATHA {stop_name} ({district or 'KL'}): " + "; ".join(lines)
    else:
        sms_text = f"PAATHA {stop_name}: No verified scheduled departures loaded for this stop code yet."

    return {
        "found": True,
        "stop_code": code,
        "stop_name": stop_name,
        "district": district,
        "departures": departures,
        "sms_text": sms_text,
    }
