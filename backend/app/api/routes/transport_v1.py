"""
Public & Authenticated REST API for Kerala Transport Infrastructure (v1).
Exposes OSM/Overpass-collected transport facilities with spatial queries, search,
category/district analytics, coverage matrix, and GeoJSON/CSV/JSON exports.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, is_postgis_enabled
from app.core.security import get_optional_user
from app.models.transport_infrastructure import (
    FacilityCorrection,
    FacilityRelationship,
    OsmImportJob,
    TransportFacility,
)
from app.osm.boundaries import boundary_manager
from app.osm.exporter import FacilityExporter
from app.osm.queries import OverpassQueryManager, TRANSPORT_CATEGORIES
from app.services.spatial import find_nearby_facilities

router = APIRouter(prefix="/api/v1/transport", tags=["Transport Infrastructure v1"])
_query_mgr = OverpassQueryManager()
_exporter = FacilityExporter()


class SuggestionRequest(BaseModel):
    proposed_changes: Dict[str, Any] = Field(..., min_length=1)
    reason: Optional[str] = Field(None, max_length=1000)


def _facility_to_dict(f: TransportFacility, *, include_tags: bool = False) -> Dict[str, Any]:
    data = {
        "id": str(f.id),
        "osm_type": f.osm_type,
        "osm_id": f.osm_id,
        "name": f.name,
        "local_name": f.local_name,
        "alt_name": f.alt_name,
        "transport_category": f.transport_category,
        "facility_type": f.facility_type,
        "latitude": f.latitude,
        "longitude": f.longitude,
        "geom_geojson": f.geom_geojson,
        "address": f.address,
        "district": f.district,
        "city": f.city,
        "operator": f.operator,
        "network": f.network,
        "accessibility_info": f.accessibility_info or {},
        "stop_code": f.stop_code,
        "gtfs_stop_id": f.gtfs_stop_id,
        "source": f.source,
        "source_attribution": f.source_attribution,
        "verification_status": f.verification_status,
        "data_quality_status": f.data_quality_status,
        "data_quality_score": f.data_quality_score,
        "quality_issues": f.quality_issues or [],
        "is_within_kerala": f.is_within_kerala,
        "duplicate_review_status": f.duplicate_review_status,
        "possible_duplicate_of_id": str(f.possible_duplicate_of_id) if f.possible_duplicate_of_id else None,
        "last_osm_update_timestamp": (
            f.last_osm_update_timestamp.isoformat() if f.last_osm_update_timestamp else None
        ),
        "last_imported_timestamp": (
            f.last_imported_timestamp.isoformat() if f.last_imported_timestamp else None
        ),
    }
    if include_tags:
        data["osm_tags"] = f.osm_tags or {}
        data["osm_version"] = f.osm_version
        data["osm_changeset"] = f.osm_changeset
    return data


def _parse_bbox(bbox_str: Optional[str]) -> Optional[tuple[float, float, float, float]]:
    if not bbox_str:
        return None
    parts = [p.strip() for p in bbox_str.split(",")]
    if len(parts) != 4:
        raise HTTPException(
            status_code=422,
            detail="bbox must have 4 comma-separated floats: south,west,north,east",
        )
    try:
        south, west, north, east = [float(x) for x in parts]
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid numeric coordinate in bbox") from exc
    if not (-90 <= south <= north <= 90 and -180 <= west <= east <= 180):
        raise HTTPException(status_code=422, detail="Invalid bbox coordinate ordering or range")
    return south, west, north, east


def _apply_facility_filters(
    query,
    *,
    category: Optional[str] = None,
    facility_type: Optional[str] = None,
    district: Optional[str] = None,
    city: Optional[str] = None,
    name: Optional[str] = None,
    bbox: Optional[str] = None,
    verification_status: Optional[str] = None,
    quality_status: Optional[str] = None,
    within_kerala: Optional[bool] = None,
):
    query = query.where(TransportFacility.is_active == True)
    if category:
        query = query.where(TransportFacility.transport_category == category.lower())
    if facility_type:
        query = query.where(TransportFacility.facility_type == facility_type.lower())
    if district:
        norm_d = boundary_manager.normalize_district_name(district) or district
        query = query.where(TransportFacility.district == norm_d)
    if city:
        query = query.where(TransportFacility.city.ilike(f"%{city.strip()}%"))
    if name:
        q = name.strip()
        query = query.where(
            or_(
                TransportFacility.name.ilike(f"%{q}%"),
                TransportFacility.local_name.ilike(f"%{q}%"),
                TransportFacility.alt_name.ilike(f"%{q}%"),
            )
        )
    if verification_status:
        query = query.where(TransportFacility.verification_status == verification_status)
    if quality_status:
        query = query.where(TransportFacility.data_quality_status == quality_status)
    if within_kerala is not None:
        query = query.where(TransportFacility.is_within_kerala == within_kerala)

    parsed_bbox = _parse_bbox(bbox)
    if parsed_bbox:
        south, west, north, east = parsed_bbox
        query = query.where(
            TransportFacility.latitude.between(south, north),
            TransportFacility.longitude.between(west, east),
        )
    return query


@router.get("/facilities/")
async def list_facilities(
    category: Optional[str] = Query(None, description="Transport category (bus, railway, metro, ferry, airport, taxi, parking_interchange)"),
    facility_type: Optional[str] = Query(None),
    district: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    name: Optional[str] = Query(None),
    bbox: Optional[str] = Query(None, description="south,west,north,east"),
    verification_status: Optional[str] = Query(None),
    quality_status: Optional[str] = Query(None),
    within_kerala: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
):
    """List transport infrastructure facilities with rich spatial & attribute filters and pagination."""
    base_q = _apply_facility_filters(
        select(TransportFacility),
        category=category,
        facility_type=facility_type,
        district=district,
        city=city,
        name=name,
        bbox=bbox,
        verification_status=verification_status,
        quality_status=quality_status,
        within_kerala=within_kerala,
    )
    count_q = _apply_facility_filters(
        select(func.count(TransportFacility.id)),
        category=category,
        facility_type=facility_type,
        district=district,
        city=city,
        name=name,
        bbox=bbox,
        verification_status=verification_status,
        quality_status=quality_status,
        within_kerala=within_kerala,
    )
    total = (await db.execute(count_q)).scalar() or 0
    rows = (
        await db.execute(
            base_q.order_by(TransportFacility.data_quality_score.desc(), TransportFacility.name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    ).scalars().all()

    return {
        "items": [_facility_to_dict(r) for r in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": max(1, (total + page_size - 1) // page_size),
        "attribution": FacilityExporter.OSM_ATTRIBUTION,
        "spatial_engine": "postgis" if is_postgis_enabled() else "bbox_haversine",
    }


@router.get("/facilities/nearby/")
async def nearby_facilities(
    lat: float = Query(..., ge=-90.0, le=90.0),
    lon: float = Query(..., ge=-180.0, le=180.0),
    radius_km: float = Query(3.0, ge=0.05, le=100.0),
    category: Optional[str] = Query(None),
    district: Optional[str] = Query(None),
    verification_status: Optional[str] = Query(None),
    limit: int = Query(30, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """Find transport facilities near (lat, lon) using PostGIS spatial queries when available."""
    norm_d = boundary_manager.normalize_district_name(district) if district else None
    matches = await find_nearby_facilities(
        db,
        lat=lat,
        lon=lon,
        radius_km=radius_km,
        category=category.lower() if category else None,
        district=norm_d or district,
        verification_status=verification_status,
        limit=limit,
    )
    return {
        "center": {"lat": lat, "lon": lon},
        "radius_km": radius_km,
        "spatial_engine": "postgis" if is_postgis_enabled() else "bbox_haversine",
        "attribution": FacilityExporter.OSM_ATTRIBUTION,
        "count": len(matches),
        "items": [
            {
                **_facility_to_dict(fac),
                "distance_meters": dist_m,
                "distance_km": round(dist_m / 1000.0, 3),
            }
            for fac, dist_m in matches
        ],
    }


@router.get("/facilities/search/")
async def search_facilities(
    q: str = Query(..., min_length=1, max_length=200),
    category: Optional[str] = Query(None),
    district: Optional[str] = Query(None),
    limit: int = Query(25, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Search facilities across English, Malayalam (`local_name`), alternate names, city, and stop code."""
    term = q.strip()
    query = select(TransportFacility).where(
        TransportFacility.is_active == True,
        or_(
            TransportFacility.name.ilike(f"%{term}%"),
            TransportFacility.local_name.ilike(f"%{term}%"),
            TransportFacility.alt_name.ilike(f"%{term}%"),
            TransportFacility.city.ilike(f"%{term}%"),
            TransportFacility.district.ilike(f"%{term}%"),
            TransportFacility.stop_code.ilike(f"%{term}%"),
        ),
    )
    if category:
        query = query.where(TransportFacility.transport_category == category.lower())
    if district:
        norm_d = boundary_manager.normalize_district_name(district) or district
        query = query.where(TransportFacility.district == norm_d)

    rows = (
        await db.execute(
            query.order_by(TransportFacility.data_quality_score.desc(), TransportFacility.name.asc()).limit(limit)
        )
    ).scalars().all()
    return {
        "query": term,
        "count": len(rows),
        "attribution": FacilityExporter.OSM_ATTRIBUTION,
        "items": [_facility_to_dict(r) for r in rows],
    }


@router.get("/facilities/export/")
async def export_facilities(
    format: str = Query("geojson", pattern="^(geojson|csv|json)$"),
    district: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    verification_status: Optional[str] = Query(None),
    quality_status: Optional[str] = Query(None),
    limit: int = Query(5000, ge=1, le=50000),
    db: AsyncSession = Depends(get_db),
):
    """Export cleaned transport infrastructure facilities as GeoJSON, CSV, or JSON with ODbL attribution."""
    q = _apply_facility_filters(
        select(TransportFacility),
        category=category,
        district=district,
        verification_status=verification_status,
        quality_status=quality_status,
    ).limit(limit)
    rows = (await db.execute(q)).scalars().all()
    filters = {
        k: v
        for k, v in {
            "district": boundary_manager.normalize_district_name(district) if district else None,
            "category": category,
            "verification_status": verification_status,
            "quality_status": quality_status,
        }.items()
        if v is not None
    }

    if format == "csv":
        csv_content = _exporter.to_csv(rows)
        return Response(
            content=csv_content,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="paatha_kerala_transport.csv"'},
        )
    if format == "json":
        payload = _exporter.to_json(rows, filters=filters)
        return JSONResponse(
            content=payload,
            headers={"Content-Disposition": 'attachment; filename="paatha_kerala_transport.json"'},
        )

    geojson = _exporter.to_geojson(rows, filters=filters)
    return JSONResponse(
        content=geojson,
        media_type="application/geo+json",
        headers={"Content-Disposition": 'attachment; filename="paatha_kerala_transport.geojson"'},
    )


@router.get("/facilities/{facility_id}/")
async def get_facility_detail(facility_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Get complete facility record including preserved OSM tags and explicit relationships."""
    res = await db.execute(select(TransportFacility).where(TransportFacility.id == facility_id))
    fac = res.scalars().first()
    if not fac:
        raise HTTPException(status_code=404, detail="Transport facility not found")

    rel_res = await db.execute(
        select(FacilityRelationship).where(
            or_(
                FacilityRelationship.parent_facility_id == fac.id,
                FacilityRelationship.child_facility_id == fac.id,
            )
        )
    )
    rels = rel_res.scalars().all()

    corr_count = (
        await db.execute(
            select(func.count(FacilityCorrection.id)).where(FacilityCorrection.facility_id == fac.id)
        )
    ).scalar() or 0

    return {
        **_facility_to_dict(fac, include_tags=True),
        "relationships": [
            {
                "id": str(r.id),
                "parent_facility_id": str(r.parent_facility_id),
                "child_facility_id": str(r.child_facility_id),
                "relationship_type": r.relationship_type,
                "source": r.source,
                "osm_relation_id": r.osm_relation_id,
            }
            for r in rels
        ],
        "pending_corrections_count": corr_count,
    }


@router.post("/facilities/{facility_id}/suggest-correction/")
async def suggest_facility_correction(
    facility_id: uuid.UUID,
    body: SuggestionRequest,
    user=Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Submit a community correction suggestion (BR-010).
    Suggestions remain pending until verified by an authorised admin or operator.
    """
    res = await db.execute(select(TransportFacility).where(TransportFacility.id == facility_id))
    fac = res.scalars().first()
    if not fac:
        raise HTTPException(status_code=404, detail="Transport facility not found")

    corr = FacilityCorrection(
        id=uuid.uuid4(),
        facility_id=fac.id,
        submitted_by_user_id=user.id if user else None,
        submission_role=user.role if user else "community_anonymous",
        proposed_changes=body.proposed_changes,
        reason=body.reason,
        status="pending_review",
    )
    db.add(corr)
    await db.commit()
    return {
        "id": str(corr.id),
        "status": "pending_review",
        "message": "Correction suggestion recorded for operator/admin review (BR-010).",
    }


@router.get("/categories/")
async def list_transport_categories(db: AsyncSession = Depends(get_db)):
    """List supported transport categories with current database counts."""
    counts_res = await db.execute(
        select(TransportFacility.transport_category, func.count(TransportFacility.id))
        .where(TransportFacility.is_active == True)
        .group_by(TransportFacility.transport_category)
    )
    counts = {row[0]: int(row[1]) for row in counts_res.all()}

    items = []
    for cat in _query_mgr.list_categories():
        cat["facility_count"] = counts.get(cat["category"], 0)
        items.append(cat)
    return {"categories": items, "total_categories": len(items)}


@router.get("/districts/")
async def list_kerala_districts(
    include_geojson: bool = Query(False, description="Include verified OSM boundary GeoJSON polygons"),
    db: AsyncSession = Depends(get_db),
):
    """List all 14 Kerala districts with verified OSM administrative metadata and facility counts."""
    counts_res = await db.execute(
        select(TransportFacility.district, func.count(TransportFacility.id))
        .where(TransportFacility.is_active == True)
        .group_by(TransportFacility.district)
    )
    counts = {row[0]: int(row[1]) for row in counts_res.all() if row[0]}

    districts = boundary_manager.list_districts()
    for d in districts:
        d["facility_count"] = counts.get(d["name"], 0)

    resp: Dict[str, Any] = {
        "state": "Kerala",
        "state_ml": "കേരളം",
        "iso3166_2": "IN-KL",
        "districts": districts,
        "attribution": FacilityExporter.OSM_ATTRIBUTION,
    }
    if include_geojson:
        resp["geojson"] = boundary_manager.get_district_geojson(None)
    return resp


@router.get("/statistics/")
async def transport_statistics(db: AsyncSession = Depends(get_db)):
    """Return comprehensive infrastructure statistics for dashboards and monitoring."""
    total = (
        await db.execute(
            select(func.count(TransportFacility.id)).where(TransportFacility.is_active == True)
        )
    ).scalar() or 0

    cat_res = await db.execute(
        select(TransportFacility.transport_category, func.count(TransportFacility.id))
        .where(TransportFacility.is_active == True)
        .group_by(TransportFacility.transport_category)
    )
    by_category = {row[0]: int(row[1]) for row in cat_res.all()}

    ftype_res = await db.execute(
        select(TransportFacility.facility_type, func.count(TransportFacility.id))
        .where(TransportFacility.is_active == True)
        .group_by(TransportFacility.facility_type)
    )
    by_facility_type = {row[0]: int(row[1]) for row in ftype_res.all()}

    dist_res = await db.execute(
        select(TransportFacility.district, func.count(TransportFacility.id))
        .where(TransportFacility.is_active == True)
        .group_by(TransportFacility.district)
    )
    by_district = {(row[0] or "Unassigned"): int(row[1]) for row in dist_res.all()}

    verif_res = await db.execute(
        select(TransportFacility.verification_status, func.count(TransportFacility.id))
        .where(TransportFacility.is_active == True)
        .group_by(TransportFacility.verification_status)
    )
    by_verification = {row[0]: int(row[1]) for row in verif_res.all()}

    qual_res = await db.execute(
        select(TransportFacility.data_quality_status, func.count(TransportFacility.id))
        .where(TransportFacility.is_active == True)
        .group_by(TransportFacility.data_quality_status)
    )
    by_quality = {row[0]: int(row[1]) for row in qual_res.all()}

    dup_count = (
        await db.execute(
            select(func.count(TransportFacility.id)).where(
                TransportFacility.duplicate_review_status == "flagged"
            )
        )
    ).scalar() or 0

    last_job_res = await db.execute(
        select(OsmImportJob)
        .where(OsmImportJob.status.in_(["completed", "partial_failed"]))
        .order_by(OsmImportJob.completed_at.desc())
        .limit(1)
    )
    last_job = last_job_res.scalars().first()

    latest_job_res = await db.execute(
        select(OsmImportJob).order_by(OsmImportJob.started_at.desc()).limit(1)
    )
    latest_job = latest_job_res.scalars().first()

    failed_jobs = (
        await db.execute(
            select(func.count(OsmImportJob.id)).where(OsmImportJob.status == "failed")
        )
    ).scalar() or 0

    return {
        "total_facilities": total,
        "by_category": by_category,
        "by_facility_type": by_facility_type,
        "by_district": by_district,
        "by_verification_status": by_verification,
        "by_quality_status": by_quality,
        "flagged_duplicates_count": dup_count,
        "incomplete_records_count": by_quality.get("incomplete", 0),
        "failed_imports_count": failed_jobs,
        "last_successful_import": (
            {
                "id": str(last_job.id),
                "scope": last_job.scope,
                "district": last_job.district,
                "status": last_job.status,
                "completed_at": last_job.completed_at.isoformat() if last_job.completed_at else None,
            }
            if last_job
            else None
        ),
        "latest_import_status": latest_job.status if latest_job else "never_run",
        "attribution": FacilityExporter.OSM_ATTRIBUTION,
    }


@router.get("/coverage/")
async def transport_coverage(db: AsyncSession = Depends(get_db)):
    """District x category coverage matrix across all 14 Kerala districts."""
    res = await db.execute(
        select(
            TransportFacility.district,
            TransportFacility.transport_category,
            func.count(TransportFacility.id),
        )
        .where(TransportFacility.is_active == True)
        .group_by(TransportFacility.district, TransportFacility.transport_category)
    )
    matrix: Dict[str, Dict[str, int]] = {}
    for district, category, cnt in res.all():
        d_key = district or "Unassigned"
        matrix.setdefault(d_key, {})[category] = int(cnt)

    districts_coverage = []
    categories = list(TRANSPORT_CATEGORIES.keys())
    for d in boundary_manager.list_districts():
        d_counts = matrix.get(d["name"], {})
        total_d = sum(d_counts.values())
        districts_coverage.append(
            {
                "code": d["code"],
                "district": d["name"],
                "district_ml": d["name_ml"],
                "zone": d["zone"],
                "total": total_d,
                "categories": {c: d_counts.get(c, 0) for c in categories},
                "has_bus": d_counts.get("bus", 0) > 0,
                "has_railway": d_counts.get("railway", 0) > 0,
                "has_ferry": d_counts.get("ferry", 0) > 0,
            }
        )

    return {
        "categories": categories,
        "districts": districts_coverage,
        "attribution": FacilityExporter.OSM_ATTRIBUTION,
    }
