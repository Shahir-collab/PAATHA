"""
Fleet, Operator, Vehicle Maintenance, Incident & Bulk Import APIs (SRS Section 5.8, 5.10, 5.16, 7).
"""

from __future__ import annotations

import csv
import io
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, record_audit_log, require_roles
from app.models.route import Route
from app.models.srs_domain import MaintenanceRecord, Operator, OperatorIncident, Vehicle
from app.services.gtfs_importer import KeralaDatasetImporter

router = APIRouter(prefix="/api/v1/fleet", tags=["Fleet & Operator Management v1"])

OPERATOR_ROLES = require_roles("admin", "operator_admin", "fleet_manager")
STAFF_ROLES = require_roles("admin", "operator_admin", "fleet_manager", "driver", "conductor", "support")


class OperatorCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    short_code: Optional[str] = None
    operator_type: str = Field("private_bus")
    district: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    supports_live_tracking: bool = False
    supports_ticketing: bool = False


class VehicleCreateRequest(BaseModel):
    operator_id: Optional[uuid.UUID] = None
    registration_number: str = Field(..., min_length=4, max_length=50)
    vehicle_type: str = "SUPER_FAST"
    mode: str = "bus"
    capacity: int = Field(40, ge=1, le=1200)
    wheelchair_accessible: Optional[bool] = None
    tracker_device_id: Optional[str] = None
    tracker_type: str = "driver_app"
    telemetry_interval_seconds: int = Field(15, ge=5, le=300)


class MaintenanceCreateRequest(BaseModel):
    vehicle_id: uuid.UUID
    record_type: str = Field(..., pattern="^(inspection|maintenance|repair|fuel_log)$")
    odometer_km: Optional[float] = Field(None, ge=0)
    issue_description: Optional[str] = None
    parts_used: Optional[str] = None
    cost_inr: float = Field(0.0, ge=0)
    fuel_liters: Optional[float] = Field(None, ge=0)
    workshop: Optional[str] = None
    responsible_staff: Optional[str] = None
    downtime_hours: float = Field(0.0, ge=0)
    next_due_date: Optional[datetime] = None


class OperatorIncidentCreateRequest(BaseModel):
    vehicle_id: Optional[uuid.UUID] = None
    operator_id: Optional[uuid.UUID] = None
    incident_type: str
    severity: str = "medium"
    description: str = Field(..., min_length=3)
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class BulkCsvRoutesRequest(BaseModel):
    csv_content: str = Field(..., min_length=10)
    dry_run: bool = False


@router.get("/operators/")
async def list_operators(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Operator).order_by(Operator.name.asc()))).scalars().all()
    return {
        "items": [
            {
                "id": str(o.id),
                "name": o.name,
                "short_code": o.short_code,
                "operator_type": o.operator_type,
                "district": o.district,
                "verification_status": o.verification_status,
                "supports_live_tracking": o.supports_live_tracking,
                "supports_ticketing": o.supports_ticketing,
                "active": o.active,
            }
            for o in rows
        ]
    }


@router.post("/operators/", status_code=201)
async def create_operator(
    body: OperatorCreateRequest,
    request: Request,
    current_user=Depends(require_roles("admin", "operator_admin")),
    db: AsyncSession = Depends(get_db),
):
    exists = (await db.execute(select(Operator).where(Operator.name == body.name))).scalars().first()
    if exists:
        raise HTTPException(status_code=400, detail="Operator with this name already exists")
    op = Operator(
        id=uuid.uuid4(),
        name=body.name.strip(),
        short_code=body.short_code,
        operator_type=body.operator_type,
        district=body.district,
        contact_email=body.contact_email,
        contact_phone=body.contact_phone,
        verification_status="operator_verified" if current_user.role == "admin" else "pending",
        supports_live_tracking=body.supports_live_tracking,
        supports_ticketing=body.supports_ticketing,
    )
    db.add(op)
    await record_audit_log(
        db,
        actor_user=current_user,
        action="operator_created",
        resource_type="operator",
        resource_id=str(op.id),
        details={"name": op.name},
        request=request,
    )
    await db.commit()
    return {"id": str(op.id), "name": op.name, "verification_status": op.verification_status}


@router.get("/vehicles/")
async def list_vehicles(
    operational_status: Optional[str] = None,
    current_user=Depends(STAFF_ROLES),
    db: AsyncSession = Depends(get_db),
):
    q = select(Vehicle)
    if current_user.role in ("driver", "conductor"):
        q = q.where(Vehicle.assigned_driver_id == current_user.id)
    elif current_user.operator_id and current_user.role != "admin":
        q = q.where(Vehicle.operator_id == current_user.operator_id)
    if operational_status:
        q = q.where(Vehicle.operational_status == operational_status)

    rows = (await db.execute(q.order_by(Vehicle.registration_number.asc()))).scalars().all()
    return {
        "items": [
            {
                "id": str(v.id),
                "operator_id": str(v.operator_id) if v.operator_id else None,
                "registration_number": v.registration_number,
                "vehicle_type": v.vehicle_type,
                "mode": v.mode,
                "capacity": v.capacity,
                "wheelchair_accessible": v.wheelchair_accessible,
                "tracker_device_id": v.tracker_device_id,
                "tracker_type": v.tracker_type,
                "operational_status": v.operational_status,
                "odometer_km": v.odometer_km,
                "last_telemetry_at": v.last_telemetry_at.isoformat() if v.last_telemetry_at else None,
                "qr_verification_code": v.qr_verification_code,
            }
            for v in rows
        ]
    }


@router.post("/vehicles/", status_code=201)
async def register_vehicle(
    body: VehicleCreateRequest,
    request: Request,
    current_user=Depends(OPERATOR_ROLES),
    db: AsyncSession = Depends(get_db),
):
    reg = body.registration_number.strip().upper()
    exists = (await db.execute(select(Vehicle).where(Vehicle.registration_number == reg))).scalars().first()
    if exists:
        raise HTTPException(status_code=400, detail="Vehicle registration number already exists")

    qr_code = f"PAATHA-VEH-{reg}-{str(uuid.uuid4())[:6].upper()}"
    veh = Vehicle(
        id=uuid.uuid4(),
        operator_id=body.operator_id or current_user.operator_id,
        registration_number=reg,
        vehicle_type=body.vehicle_type,
        mode=body.mode,
        capacity=body.capacity,
        wheelchair_accessible=body.wheelchair_accessible,
        tracker_device_id=body.tracker_device_id,
        tracker_type=body.tracker_type,
        telemetry_interval_seconds=body.telemetry_interval_seconds,
        qr_verification_code=qr_code,
    )
    db.add(veh)
    await record_audit_log(
        db,
        actor_user=current_user,
        action="vehicle_registered",
        resource_type="vehicle",
        resource_id=str(veh.id),
        details={"registration_number": reg, "tracker_type": body.tracker_type},
        request=request,
    )
    await db.commit()
    return {"id": str(veh.id), "registration_number": veh.registration_number, "qr_verification_code": qr_code}


@router.get("/vehicles/verify/{identifier}/")
async def verify_vehicle_by_qr_or_reg(identifier: str, db: AsyncSession = Depends(get_db)):
    """Passenger vehicle verification by registration number or in-vehicle QR code (FR-118)."""
    ident = identifier.strip().upper()
    res = await db.execute(
        select(Vehicle).where(
            (Vehicle.registration_number == ident) | (Vehicle.qr_verification_code == ident)
        )
    )
    veh = res.scalars().first()
    if not veh:
        return {"verified": False, "identifier": ident, "message": "Vehicle not found in verified PAATHA registry."}
    return {
        "verified": True,
        "registration_number": veh.registration_number,
        "vehicle_type": veh.vehicle_type,
        "mode": veh.mode,
        "operational_status": veh.operational_status,
        "wheelchair_accessible": veh.wheelchair_accessible,
    }


@router.get("/maintenance/")
async def list_maintenance_records(
    vehicle_id: Optional[uuid.UUID] = None,
    current_user=Depends(OPERATOR_ROLES),
    db: AsyncSession = Depends(get_db),
):
    q = select(MaintenanceRecord)
    if vehicle_id:
        q = q.where(MaintenanceRecord.vehicle_id == vehicle_id)
    rows = (await db.execute(q.order_by(MaintenanceRecord.service_date.desc()).limit(100))).scalars().all()
    return {
        "items": [
            {
                "id": str(m.id),
                "vehicle_id": str(m.vehicle_id),
                "record_type": m.record_type,
                "service_date": m.service_date.isoformat(),
                "odometer_km": m.odometer_km,
                "issue_description": m.issue_description,
                "parts_used": m.parts_used,
                "cost_inr": m.cost_inr,
                "fuel_liters": m.fuel_liters,
                "workshop": m.workshop,
                "responsible_staff": m.responsible_staff,
                "downtime_hours": m.downtime_hours,
                "next_due_date": m.next_due_date.isoformat() if m.next_due_date else None,
            }
            for m in rows
        ]
    }


@router.post("/maintenance/", status_code=201)
async def create_maintenance_record(
    body: MaintenanceCreateRequest,
    request: Request,
    current_user=Depends(OPERATOR_ROLES),
    db: AsyncSession = Depends(get_db),
):
    veh = (await db.execute(select(Vehicle).where(Vehicle.id == body.vehicle_id))).scalars().first()
    if not veh:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    rec = MaintenanceRecord(
        id=uuid.uuid4(),
        vehicle_id=veh.id,
        record_type=body.record_type,
        odometer_km=body.odometer_km,
        issue_description=body.issue_description,
        parts_used=body.parts_used,
        cost_inr=body.cost_inr,
        fuel_liters=body.fuel_liters,
        workshop=body.workshop,
        responsible_staff=body.responsible_staff,
        downtime_hours=body.downtime_hours,
        next_due_date=body.next_due_date,
        recorded_by_user_id=current_user.id,
    )
    if body.odometer_km is not None and body.odometer_km > veh.odometer_km:
        veh.odometer_km = body.odometer_km
    db.add(rec)
    await record_audit_log(
        db,
        actor_user=current_user,
        action="maintenance_logged",
        resource_type="maintenance_record",
        resource_id=str(rec.id),
        details={"vehicle_id": str(veh.id), "record_type": body.record_type, "cost_inr": body.cost_inr},
        request=request,
    )
    await db.commit()
    return {"id": str(rec.id), "vehicle_id": str(veh.id), "record_type": rec.record_type}


@router.get("/incidents/")
async def list_operator_incidents(
    status: Optional[str] = None,
    current_user=Depends(STAFF_ROLES),
    db: AsyncSession = Depends(get_db),
):
    q = select(OperatorIncident)
    if status:
        q = q.where(OperatorIncident.status == status)
    rows = (await db.execute(q.order_by(OperatorIncident.created_at.desc()).limit(100))).scalars().all()
    return {
        "items": [
            {
                "id": str(i.id),
                "vehicle_id": str(i.vehicle_id) if i.vehicle_id else None,
                "incident_type": i.incident_type,
                "severity": i.severity,
                "description": i.description,
                "status": i.status,
                "response_actions": i.response_actions,
                "closure_notes": i.closure_notes,
                "created_at": i.created_at.isoformat(),
                "resolved_at": i.resolved_at.isoformat() if i.resolved_at else None,
            }
            for i in rows
        ]
    }


@router.post("/incidents/", status_code=201)
async def create_operator_incident(
    body: OperatorIncidentCreateRequest,
    request: Request,
    current_user=Depends(STAFF_ROLES),
    db: AsyncSession = Depends(get_db),
):
    inc = OperatorIncident(
        id=uuid.uuid4(),
        operator_id=body.operator_id or current_user.operator_id,
        vehicle_id=body.vehicle_id,
        incident_type=body.incident_type,
        severity=body.severity,
        description=body.description,
        latitude=body.latitude,
        longitude=body.longitude,
        reported_by_user_id=current_user.id,
    )
    db.add(inc)
    await record_audit_log(
        db,
        actor_user=current_user,
        action="operator_incident_logged",
        resource_type="operator_incident",
        resource_id=str(inc.id),
        details={"incident_type": body.incident_type, "severity": body.severity},
        request=request,
    )
    await db.commit()
    return {"id": str(inc.id), "status": inc.status}


@router.post("/bulk-import/")
async def bulk_import_routes_csv(
    body: BulkCsvRoutesRequest,
    request: Request,
    current_user=Depends(OPERATOR_ROLES),
    db: AsyncSession = Depends(get_db),
):
    """
    Operator CSV bulk route/timetable import with strict validation (FR-138, AC-18).
    Rejects the batch with row-level errors and leaves published data untouched if any row is invalid.
    """
    reader = csv.DictReader(io.StringIO(body.csv_content))
    required_cols = {"name", "origin", "destination", "mode"}
    if not reader.fieldnames or not required_cols.issubset({c.strip() for c in reader.fieldnames}):
        raise HTTPException(
            status_code=422,
            detail=f"CSV must contain header columns: {sorted(required_cols)}",
        )

    errors: List[Dict[str, Any]] = []
    valid_rows: List[Dict[str, Any]] = []
    valid_modes = {"bus", "metro", "railway", "ferry", "shuttle"}

    for idx, row in enumerate(reader, start=2):
        name = (row.get("name") or "").strip()
        origin = (row.get("origin") or "").strip()
        dest = (row.get("destination") or "").strip()
        mode = (row.get("mode") or "").strip().lower()
        dist_raw = (row.get("distance_km") or "").strip()
        fare_raw = (row.get("base_fare_inr") or "").strip()

        row_errs = []
        if not name:
            row_errs.append("name is required")
        if not origin:
            row_errs.append("origin is required")
        if not dest:
            row_errs.append("destination is required")
        if mode not in valid_modes:
            row_errs.append(f"invalid mode '{mode}'")
        dist_val = None
        if dist_raw:
            try:
                dist_val = float(dist_raw)
                if dist_val <= 0:
                    row_errs.append("distance_km must be positive")
            except ValueError:
                row_errs.append("distance_km must be numeric")
        fare_val = None
        if fare_raw:
            try:
                fare_val = float(fare_raw)
                if fare_val < 0:
                    row_errs.append("base_fare_inr cannot be negative")
            except ValueError:
                row_errs.append("base_fare_inr must be numeric")

        if row_errs:
            errors.append({"row": idx, "errors": row_errs})
        else:
            valid_rows.append(
                {
                    "name": name,
                    "origin": origin,
                    "destination": dest,
                    "mode": mode,
                    "via_text": (row.get("via_text") or "").strip() or None,
                    "distance_km": dist_val,
                    "base_fare_inr": fare_val,
                }
            )

    if errors:
        return {
            "accepted": False,
            "published_count": 0,
            "row_errors": errors,
            "message": "Bulk import rejected due to validation errors; published routes were not modified.",
        }

    if body.dry_run:
        return {"accepted": True, "dry_run": True, "validated_rows": len(valid_rows), "row_errors": []}

    for r in valid_rows:
        db.add(
            Route(
                id=uuid.uuid4(),
                name=r["name"],
                mode=r["mode"],
                operator_id=current_user.operator_id,
                origin=r["origin"],
                destination=r["destination"],
                via_text=r["via_text"],
                distance_km=r["distance_km"],
                base_fare_inr=r["base_fare_inr"],
                source="OPERATOR_BULK_CSV",
            )
        )

    await record_audit_log(
        db,
        actor_user=current_user,
        action="bulk_routes_imported",
        resource_type="route",
        details={"count": len(valid_rows)},
        request=request,
    )
    await db.commit()
    return {"accepted": True, "published_count": len(valid_rows), "row_errors": []}


@router.get("/analytics/")
async def fleet_analytics(db: AsyncSession = Depends(get_db)):
    total_vehicles = (await db.execute(select(func.count(Vehicle.id)))).scalar() or 0
    active_vehicles = (
        await db.execute(select(func.count(Vehicle.id)).where(Vehicle.operational_status == "active"))
    ).scalar() or 0
    open_incidents = (
        await db.execute(select(func.count(OperatorIncident.id)).where(OperatorIncident.status == "open"))
    ).scalar() or 0
    total_maint_cost = (await db.execute(select(func.sum(MaintenanceRecord.cost_inr)))).scalar() or 0.0
    ksrtc_perf = KeralaDatasetImporter().read_ksrtc_district_performance()

    return {
        "fleet": {
            "total_vehicles": total_vehicles,
            "active_vehicles": active_vehicles,
            "open_incidents": open_incidents,
            "maintenance_spend_inr": round(float(total_maint_cost), 2),
        },
        "ksrtc_district_performance": ksrtc_perf,
    }
