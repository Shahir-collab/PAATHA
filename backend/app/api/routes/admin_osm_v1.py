"""
Admin-only OpenStreetMap Ingestion, Verification, Duplicate Resolution & Audit APIs.
Strictly protected by JWT authentication and RBAC (admin / operator_admin roles).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import record_audit_log, require_roles
from app.models.transport_infrastructure import (
    FacilityCorrection,
    OsmImportJob,
    TransportFacility,
)
from app.models.srs_domain import AuditLog
from app.osm.boundaries import boundary_manager
from app.osm.normalizer import normalize_name_for_search
from app.osm.pipeline import OsmIngestionPipeline, schedule_background_import
from app.osm.queries import TRANSPORT_CATEGORIES
from app.services.gtfs_importer import KeralaDatasetImporter

router = APIRouter(prefix="/api/v1/admin", tags=["Admin OSM & Governance v1"])

ADMIN_OR_OPERATOR = require_roles("admin", "operator_admin")
ADMIN_ONLY = require_roles("admin")


class OsmImportRequest(BaseModel):
    scope: str = Field("kerala", pattern="^(kerala|district|city|bbox)$")
    district: Optional[str] = None
    city: Optional[str] = None
    bbox: Optional[List[float]] = Field(None, min_length=4, max_length=4)
    categories: Optional[List[str]] = None
    run_async: bool = True
    bypass_cache: bool = False


class DistrictImportRequest(BaseModel):
    district: str
    categories: Optional[List[str]] = None
    run_async: bool = True
    bypass_cache: bool = False


class FacilityVerifyRequest(BaseModel):
    verification_status: str = Field(
        "admin_verified",
        pattern="^(automatically_validated|operator_verified|admin_verified)$",
    )
    notes: Optional[str] = None


class FacilityCorrectRequest(BaseModel):
    name: Optional[str] = None
    local_name: Optional[str] = None
    alt_name: Optional[str] = None
    transport_category: Optional[str] = None
    facility_type: Optional[str] = None
    district: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None
    operator: Optional[str] = None
    network: Optional[str] = None
    accessibility_info: Optional[Dict[str, Any]] = None
    approve_correction_id: Optional[uuid.UUID] = None
    reason: Optional[str] = None


class DuplicateResolveRequest(BaseModel):
    action: str = Field(..., pattern="^(confirm_duplicate|mark_distinct)$")
    notes: Optional[str] = None


class LocalDatasetImportRequest(BaseModel):
    include_seed: bool = True
    include_kmrl: bool = True
    include_kochi_transport: bool = True
    include_ksrtc_gtfs: bool = False
    ksrtc_max_stops: int = Field(5000, ge=100, le=60000)


def _job_to_dict(job: OsmImportJob) -> Dict[str, Any]:
    return {
        "id": str(job.id),
        "scope": job.scope,
        "district": job.district,
        "city": job.city,
        "bbox": job.bbox,
        "categories": job.categories or [],
        "data_source": job.data_source,
        "status": job.status,
        "total_fetched": job.total_fetched,
        "inserted_count": job.inserted_count,
        "updated_count": job.updated_count,
        "skipped_count": job.skipped_count,
        "duplicate_flagged_count": job.duplicate_flagged_count,
        "invalid_rejected_count": job.invalid_rejected_count,
        "incomplete_count": job.incomplete_count,
        "category_breakdown": job.category_breakdown or {},
        "error_message": job.error_message,
        "is_scheduled": job.is_scheduled,
        "retry_of_job_id": str(job.retry_of_job_id) if job.retry_of_job_id else None,
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
    }


@router.post("/osm/import/", status_code=202)
async def trigger_osm_import(
    body: OsmImportRequest,
    request: Request,
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    """Trigger OSM transport data extraction (non-blocking background job by default)."""
    if body.scope == "district" and not body.district:
        raise HTTPException(status_code=422, detail="district is required when scope='district'")
    if body.scope == "city" and not body.city:
        raise HTTPException(status_code=422, detail="city is required when scope='city'")
    if body.scope == "bbox" and not body.bbox:
        raise HTTPException(status_code=422, detail="bbox [south,west,north,east] is required when scope='bbox'")
    if body.bbox and not boundary_manager.validate_bbox_in_kerala(tuple(body.bbox)):
        raise HTTPException(status_code=422, detail="Provided bbox is invalid or outside Kerala")

    pipeline = OsmIngestionPipeline()
    try:
        job = await pipeline.create_import_job(
            db,
            scope=body.scope,
            district=body.district,
            city=body.city,
            bbox=tuple(body.bbox) if body.bbox else None,
            categories=body.categories,
            triggered_by_user_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    await record_audit_log(
        db,
        actor_user=current_user,
        action="osm_import_triggered",
        resource_type="osm_import_job",
        resource_id=str(job.id),
        details={"scope": body.scope, "district": job.district, "categories": job.categories},
        request=request,
    )
    await db.commit()

    if body.run_async:
        schedule_background_import(job.id, bypass_cache=body.bypass_cache)
        return {"message": "OSM import job queued in background", "job": _job_to_dict(job)}

    completed_job = await pipeline.execute_job(db, job, bypass_cache=body.bypass_cache)
    return {"message": "OSM import job executed", "job": _job_to_dict(completed_job)}


@router.post("/osm/import/district/", status_code=202)
async def trigger_district_osm_import(
    body: DistrictImportRequest,
    request: Request,
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    """Trigger OSM transport extraction for a selected Kerala district."""
    req = OsmImportRequest(
        scope="district",
        district=body.district,
        categories=body.categories,
        run_async=body.run_async,
        bypass_cache=body.bypass_cache,
    )
    return await trigger_osm_import(req, request=request, current_user=current_user, db=db)


@router.get("/osm/import-history/")
async def get_import_history(
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    """List Overpass API extraction & synchronization history."""
    query = select(OsmImportJob)
    count_q = select(func.count(OsmImportJob.id))
    if status:
        query = query.where(OsmImportJob.status == status)
        count_q = count_q.where(OsmImportJob.status == status)
    total = (await db.execute(count_q)).scalar() or 0
    jobs = (
        await db.execute(
            query.order_by(OsmImportJob.started_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).scalars().all()
    return {"items": [_job_to_dict(j) for j in jobs], "total": total, "page": page, "page_size": page_size}


@router.get("/osm/import-history/{job_id}/")
async def get_import_job_detail(
    job_id: uuid.UUID,
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(OsmImportJob).where(OsmImportJob.id == job_id))
    job = res.scalars().first()
    if not job:
        raise HTTPException(status_code=404, detail="Import job not found")
    return _job_to_dict(job)


@router.post("/osm/import/{job_id}/retry/", status_code=202)
async def retry_import_job(
    job_id: uuid.UUID,
    request: Request,
    run_async: bool = Query(True),
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    """Retry a failed or partially failed OSM import job."""
    res = await db.execute(select(OsmImportJob).where(OsmImportJob.id == job_id))
    old_job = res.scalars().first()
    if not old_job:
        raise HTTPException(status_code=404, detail="Import job not found")

    pipeline = OsmIngestionPipeline()
    new_job = await pipeline.create_import_job(
        db,
        scope=old_job.scope,
        district=old_job.district,
        city=old_job.city,
        bbox=tuple(old_job.bbox) if old_job.bbox else None,
        categories=old_job.categories,
        triggered_by_user_id=current_user.id,
        retry_of_job_id=old_job.id,
    )
    await record_audit_log(
        db,
        actor_user=current_user,
        action="osm_import_retried",
        resource_type="osm_import_job",
        resource_id=str(new_job.id),
        details={"retry_of_job_id": str(old_job.id)},
        request=request,
    )
    await db.commit()

    if run_async:
        schedule_background_import(new_job.id, bypass_cache=True)
        return {"message": "Retry job queued", "job": _job_to_dict(new_job)}
    completed = await pipeline.execute_job(db, new_job, bypass_cache=True)
    return {"message": "Retry job completed", "job": _job_to_dict(completed)}


@router.get("/osm/duplicates/")
async def list_flagged_duplicates(
    page: int = Query(1, ge=1),
    page_size: int = Query(30, ge=1, le=100),
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    """List facilities flagged as potential geographical duplicates for human review."""
    total = (
        await db.execute(
            select(func.count(TransportFacility.id)).where(
                TransportFacility.duplicate_review_status == "flagged"
            )
        )
    ).scalar() or 0
    rows = (
        await db.execute(
            select(TransportFacility)
            .where(TransportFacility.duplicate_review_status == "flagged")
            .order_by(TransportFacility.updated_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).scalars().all()

    items = []
    for f in rows:
        target = None
        if f.possible_duplicate_of_id:
            t_res = await db.execute(
                select(TransportFacility).where(TransportFacility.id == f.possible_duplicate_of_id)
            )
            t = t_res.scalars().first()
            if t:
                target = {
                    "id": str(t.id),
                    "osm_type": t.osm_type,
                    "osm_id": t.osm_id,
                    "name": t.name,
                    "local_name": t.local_name,
                    "latitude": t.latitude,
                    "longitude": t.longitude,
                    "facility_type": t.facility_type,
                }
        items.append(
            {
                "id": str(f.id),
                "osm_type": f.osm_type,
                "osm_id": f.osm_id,
                "name": f.name,
                "local_name": f.local_name,
                "transport_category": f.transport_category,
                "facility_type": f.facility_type,
                "district": f.district,
                "latitude": f.latitude,
                "longitude": f.longitude,
                "duplicate_review_status": f.duplicate_review_status,
                "candidate_target": target,
            }
        )
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("/osm/duplicates/{facility_id}/resolve/")
async def resolve_duplicate_flag(
    facility_id: uuid.UUID,
    body: DuplicateResolveRequest,
    request: Request,
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(TransportFacility).where(TransportFacility.id == facility_id))
    fac = res.scalars().first()
    if not fac:
        raise HTTPException(status_code=404, detail="Facility not found")

    if body.action == "confirm_duplicate":
        fac.duplicate_review_status = "confirmed_duplicate"
        fac.is_active = False
    else:
        fac.duplicate_review_status = "marked_distinct"
        fac.possible_duplicate_of_id = None

    await record_audit_log(
        db,
        actor_user=current_user,
        action="duplicate_resolved",
        resource_type="transport_facility",
        resource_id=str(fac.id),
        details={"resolution": body.action, "notes": body.notes},
        request=request,
    )
    await db.commit()
    return {"id": str(fac.id), "duplicate_review_status": fac.duplicate_review_status, "is_active": fac.is_active}


@router.post("/transport/facilities/{facility_id}/verify/")
async def verify_facility(
    facility_id: uuid.UUID,
    body: FacilityVerifyRequest,
    request: Request,
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    """Explicitly promote facility verification status (admin_verified / operator_verified / automatically_validated)."""
    res = await db.execute(select(TransportFacility).where(TransportFacility.id == facility_id))
    fac = res.scalars().first()
    if not fac:
        raise HTTPException(status_code=404, detail="Transport facility not found")

    if body.verification_status == "admin_verified" and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only system administrators may mark admin_verified")

    previous = fac.verification_status
    fac.verification_status = body.verification_status
    fac.updated_at = datetime.now(timezone.utc)

    await record_audit_log(
        db,
        actor_user=current_user,
        action="facility_verified",
        resource_type="transport_facility",
        resource_id=str(fac.id),
        details={"from": previous, "to": body.verification_status, "notes": body.notes},
        request=request,
    )
    await db.commit()
    return {"id": str(fac.id), "verification_status": fac.verification_status}


@router.post("/transport/facilities/{facility_id}/correct/")
async def correct_facility(
    facility_id: uuid.UUID,
    body: FacilityCorrectRequest,
    request: Request,
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    """Apply an authorised correction to a transport facility and record an auditable trail."""
    res = await db.execute(select(TransportFacility).where(TransportFacility.id == facility_id))
    fac = res.scalars().first()
    if not fac:
        raise HTTPException(status_code=404, detail="Transport facility not found")

    changes: Dict[str, Any] = {}
    if body.name is not None:
        fac.name = body.name.strip() or None
        fac.name_normalized = normalize_name_for_search(fac.name or fac.local_name)
        changes["name"] = fac.name
    if body.local_name is not None:
        fac.local_name = body.local_name.strip() or None
        changes["local_name"] = fac.local_name
    if body.alt_name is not None:
        fac.alt_name = body.alt_name.strip() or None
        changes["alt_name"] = fac.alt_name
    if body.transport_category is not None:
        if body.transport_category not in TRANSPORT_CATEGORIES and body.transport_category != "other":
            raise HTTPException(status_code=422, detail="Invalid transport_category")
        fac.transport_category = body.transport_category
        changes["transport_category"] = fac.transport_category
    if body.facility_type is not None:
        fac.facility_type = body.facility_type
        changes["facility_type"] = fac.facility_type
    if body.district is not None:
        norm_d = boundary_manager.normalize_district_name(body.district)
        if not norm_d:
            raise HTTPException(status_code=422, detail=f"Unknown Kerala district: {body.district}")
        fac.district = norm_d
        changes["district"] = norm_d
    if body.city is not None:
        fac.city = body.city.strip() or None
        changes["city"] = fac.city
    if body.address is not None:
        fac.address = body.address.strip() or None
        changes["address"] = fac.address
    if body.operator is not None:
        fac.operator = body.operator.strip() or None
        changes["operator"] = fac.operator
    if body.network is not None:
        fac.network = body.network.strip() or None
        changes["network"] = fac.network
    if body.accessibility_info is not None:
        merged_acc = dict(fac.accessibility_info or {})
        merged_acc.update(body.accessibility_info)
        fac.accessibility_info = merged_acc
        changes["accessibility_info"] = merged_acc

    if body.approve_correction_id:
        c_res = await db.execute(
            select(FacilityCorrection).where(FacilityCorrection.id == body.approve_correction_id)
        )
        corr = c_res.scalars().first()
        if corr:
            corr.status = "approved"
            corr.reviewed_by_user_id = current_user.id
            corr.reviewed_at = datetime.now(timezone.utc)
            corr.review_notes = body.reason

    fac.verification_status = "admin_verified" if current_user.role == "admin" else "operator_verified"
    fac.updated_at = datetime.now(timezone.utc)

    db.add(
        FacilityCorrection(
            id=uuid.uuid4(),
            facility_id=fac.id,
            submitted_by_user_id=current_user.id,
            submission_role=current_user.role,
            proposed_changes=changes,
            reason=body.reason,
            status="approved",
            reviewed_by_user_id=current_user.id,
            reviewed_at=datetime.now(timezone.utc),
        )
    )
    await record_audit_log(
        db,
        actor_user=current_user,
        action="facility_corrected",
        resource_type="transport_facility",
        resource_id=str(fac.id),
        details={"changes": changes, "reason": body.reason},
        request=request,
    )
    await db.commit()
    return {"id": str(fac.id), "verification_status": fac.verification_status, "applied_changes": changes}


@router.get("/corrections/")
async def list_pending_corrections(
    status: str = Query("pending_review"),
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(FacilityCorrection)
            .where(FacilityCorrection.status == status)
            .order_by(FacilityCorrection.created_at.desc())
            .limit(100)
        )
    ).scalars().all()
    return {
        "items": [
            {
                "id": str(c.id),
                "facility_id": str(c.facility_id),
                "submission_role": c.submission_role,
                "proposed_changes": c.proposed_changes,
                "reason": c.reason,
                "status": c.status,
                "created_at": c.created_at.isoformat(),
            }
            for c in rows
        ]
    }


@router.get("/audit-logs/")
async def list_audit_logs(
    limit: int = Query(100, ge=1, le=500),
    current_user=Depends(ADMIN_ONLY),
    db: AsyncSession = Depends(get_db),
):
    """View tamper-evident administrative audit records (FR-105)."""
    rows = (
        await db.execute(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit))
    ).scalars().all()
    return {
        "items": [
            {
                "id": str(a.id),
                "actor_user_id": str(a.actor_user_id) if a.actor_user_id else None,
                "actor_role": a.actor_role,
                "action": a.action,
                "resource_type": a.resource_type,
                "resource_id": a.resource_id,
                "details": a.details,
                "ip_address": a.ip_address,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in rows
        ]
    }


@router.post("/datasets/import-local/")
async def import_local_kerala_datasets(
    body: LocalDatasetImportRequest,
    request: Request,
    current_user=Depends(ADMIN_OR_OPERATOR),
    db: AsyncSession = Depends(get_db),
):
    """Import provided Kerala GTFS & KSRTC seed datasets into PAATHA."""
    importer = KeralaDatasetImporter()
    summary: Dict[str, Any] = {}
    if body.include_seed:
        summary["seed"] = await importer.import_seed_and_depots(db)
    if body.include_kmrl:
        summary["kmrl"] = await importer.import_gtfs_feed(db, "KMRLOpenData", max_stops=500, max_routes=100)
    if body.include_kochi_transport:
        summary["kochi_transport"] = await importer.import_gtfs_feed(
            db, "KochiTransport", max_stops=5000, max_routes=1000
        )
    if body.include_ksrtc_gtfs:
        summary["kerala_ksrtc"] = await importer.import_gtfs_feed(
            db, "kerala-ksrtc", max_stops=body.ksrtc_max_stops, max_routes=2000
        )

    await record_audit_log(
        db,
        actor_user=current_user,
        action="local_gtfs_datasets_imported",
        resource_type="dataset",
        details=summary,
        request=request,
    )
    await db.commit()
    return {"status": "completed", "summary": summary}
