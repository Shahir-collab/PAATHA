"""
End-to-end OSM Transport Infrastructure Ingestion & Synchronisation Pipeline:
Overpass API -> Raw OSM JSON -> Parsing -> Normalisation -> Validation ->
Duplicate Detection -> PostgreSQL/PostGIS -> ImportJob Logging.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple
import uuid

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import async_session_maker, is_postgis_enabled
from app.models.transport_infrastructure import (
    AdminBoundary,
    FacilityRelationship,
    OsmImportJob,
    TransportFacility,
)

from .boundaries import boundary_manager
from .client import BaseOsmDataSource, build_osm_data_source
from .deduplicator import FacilityDeduplicator
from .normalizer import NormalizedFacility, OsmFacilityNormalizer
from .parser import OsmResponseParser, ParsedOsmElement
from .queries import OverpassQueryManager, TRANSPORT_CATEGORIES
from .validator import FacilityValidator

logger = logging.getLogger(__name__)

# Track active background import tasks so they aren't garbage-collected
_ACTIVE_IMPORT_TASKS: set[asyncio.Task] = set()


class OsmIngestionPipeline:
    """Orchestrates extraction, cleaning, validation, deduplication, and persistence."""

    def __init__(
        self,
        *,
        data_source: Optional[BaseOsmDataSource] = None,
        query_manager: Optional[OverpassQueryManager] = None,
        parser: Optional[OsmResponseParser] = None,
        normalizer: Optional[OsmFacilityNormalizer] = None,
        validator: Optional[FacilityValidator] = None,
        deduplicator: Optional[FacilityDeduplicator] = None,
    ):
        self.data_source = data_source or build_osm_data_source()
        self.query_manager = query_manager or OverpassQueryManager()
        self.parser = parser or OsmResponseParser()
        self.normalizer = normalizer or OsmFacilityNormalizer()
        self.validator = validator or FacilityValidator()
        self.deduplicator = deduplicator or FacilityDeduplicator()

    async def sync_boundaries_to_db(self, db: AsyncSession) -> int:
        """Persist verified Kerala state & 14-district boundary metadata to admin_boundaries."""
        boundary_manager.ensure_loaded()
        upserted = 0

        state_fc = boundary_manager.get_district_geojson(None)
        # Load state GeoJSON directly if present
        state_file = boundary_manager.boundaries_dir / "kerala_state.geojson"
        features = []
        if state_file.exists():
            import json
            with open(state_file, "r", encoding="utf-8") as fh:
                features.extend(json.load(fh).get("features", []))
        features.extend(state_fc.get("features", []))

        for feat in features:
            props = feat.get("properties", {})
            osm_id = props.get("osm_id")
            if not osm_id:
                continue
            existing_res = await db.execute(
                select(AdminBoundary).where(AdminBoundary.osm_id == int(osm_id))
            )
            existing = existing_res.scalars().first()
            centroid = props.get("centroid") or [10.8505, 76.2711]
            if existing:
                existing.name = props.get("name", existing.name)
                existing.name_ml = props.get("name_ml", existing.name_ml)
                existing.bbox = props.get("bbox", existing.bbox)
                existing.geometry_geojson = feat.get("geometry", existing.geometry_geojson)
            else:
                db.add(
                    AdminBoundary(
                        osm_type="relation",
                        osm_id=int(osm_id),
                        overpass_area_id=int(props.get("overpass_area_id", 3600000000 + int(osm_id))),
                        name=props.get("name", "Kerala"),
                        name_ml=props.get("name_ml"),
                        admin_level=int(props.get("admin_level", 5)),
                        wikidata=props.get("wikidata"),
                        bbox=props.get("bbox", [8.17, 74.85, 12.80, 77.42]),
                        centroid_lat=float(centroid[0]),
                        centroid_lon=float(centroid[1]),
                        geometry_geojson=feat.get("geometry", {}),
                    )
                )
            upserted += 1

        await db.commit()
        return upserted

    async def create_import_job(
        self,
        db: AsyncSession,
        *,
        scope: str,
        district: Optional[str] = None,
        city: Optional[str] = None,
        bbox: Optional[Tuple[float, float, float, float]] = None,
        categories: Optional[List[str]] = None,
        triggered_by_user_id: Optional[uuid.UUID] = None,
        is_scheduled: bool = False,
        retry_of_job_id: Optional[uuid.UUID] = None,
    ) -> OsmImportJob:
        norm_district = boundary_manager.normalize_district_name(district) if district else None
        if district and not norm_district:
            raise ValueError(f"Unknown Kerala district: '{district}'")

        cats = categories or list(TRANSPORT_CATEGORIES.keys())
        for cat in cats:
            if cat not in TRANSPORT_CATEGORIES:
                raise ValueError(f"Unknown transport category: '{cat}'")

        job = OsmImportJob(
            id=uuid.uuid4(),
            scope=scope,
            district=norm_district,
            city=city,
            bbox=list(bbox) if bbox else None,
            categories=cats,
            data_source=settings.OSM_DATA_SOURCE_MODE,
            status="queued",
            is_scheduled=is_scheduled,
            retry_of_job_id=retry_of_job_id,
            triggered_by_user_id=triggered_by_user_id,
            started_at=datetime.now(timezone.utc),
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)
        return job

    async def execute_job(
        self,
        db: AsyncSession,
        job: OsmImportJob,
        *,
        enforce_kerala_boundary: bool = True,
        bypass_cache: bool = False,
    ) -> OsmImportJob:
        """Execute an OsmImportJob sequentially per category to avoid Overpass overload."""
        job.status = "running"
        job.started_at = datetime.now(timezone.utc)
        await db.commit()

        categories = job.categories or list(TRANSPORT_CATEGORIES.keys())
        breakdown: Dict[str, Dict] = {}
        errors: List[str] = []

        total_fetched = 0
        inserted = 0
        updated = 0
        skipped = 0
        dup_flagged = 0
        invalid_rejected = 0
        incomplete = 0
        pending_stop_area_relations: List[ParsedOsmElement] = []

        for cat in categories:
            try:
                query = self.query_manager.build_query(
                    cat,
                    scope=job.scope,
                    district=job.district,
                    city=job.city,
                    bbox=tuple(job.bbox) if job.bbox else None,
                    timeout_seconds=settings.OVERPASS_TIMEOUT_SECONDS,
                )
                if hasattr(self.data_source, "fetch_elements"):
                    try:
                        payload = await self.data_source.fetch_elements(
                            query,
                            cache_key_hint=f"{job.scope}:{job.district or job.city or 'all'}:{cat}",
                            bypass_cache=bypass_cache,
                        )
                    except TypeError:
                        payload = await self.data_source.fetch_elements(query)
                else:
                    raise RuntimeError("Configured OSM data source has no fetch_elements method")

                parsed = self.parser.parse_response(payload, hint_category=cat)
                total_fetched += len(parsed)

                cat_stats = {
                    "fetched": len(parsed),
                    "inserted": 0,
                    "updated": 0,
                    "invalid": 0,
                    "duplicates_flagged": 0,
                    "incomplete": 0,
                }

                # Deduplicate within current payload batch by (osm_type, osm_id)
                seen_in_batch = set()
                for elem in parsed:
                    key = self.deduplicator.source_key(elem.osm_type, elem.osm_id)
                    if key in seen_in_batch:
                        skipped += 1
                        continue
                    seen_in_batch.add(key)

                    if elem.osm_type == "relation" and elem.tags.get("public_transport") == "stop_area":
                        pending_stop_area_relations.append(elem)

                    norm = self.normalizer.normalize(elem)
                    val = self.validator.validate(
                        norm, enforce_kerala_boundary=enforce_kerala_boundary
                    )
                    if not val.is_valid:
                        invalid_rejected += 1
                        cat_stats["invalid"] += 1
                        continue

                    if val.data_quality_status == "incomplete":
                        incomplete += 1
                        cat_stats["incomplete"] += 1

                    action, was_dup_flagged = await self._persist_facility(db, norm, val)
                    if action == "inserted":
                        inserted += 1
                        cat_stats["inserted"] += 1
                    elif action == "updated":
                        updated += 1
                        cat_stats["updated"] += 1
                    if was_dup_flagged:
                        dup_flagged += 1
                        cat_stats["duplicates_flagged"] += 1

                await db.commit()
                breakdown[cat] = cat_stats

            except Exception as exc:
                logger.exception("OSM import category '%s' failed: %s", cat, exc)
                await db.rollback()
                errors.append(f"{cat}: {exc}")
                breakdown[cat] = {"error": str(exc)}

        # Process explicit OSM stop_area relationships after facilities are persisted
        if pending_stop_area_relations:
            try:
                rel_count = await self._persist_stop_area_relationships(db, pending_stop_area_relations)
                breakdown["_relationships_linked"] = {"count": rel_count}
                await db.commit()
            except Exception as exc:
                logger.warning("Failed linking stop_area relationships: %s", exc)
                await db.rollback()

        job.total_fetched = total_fetched
        job.inserted_count = inserted
        job.updated_count = updated
        job.skipped_count = skipped
        job.duplicate_flagged_count = dup_flagged
        job.invalid_rejected_count = invalid_rejected
        job.incomplete_count = incomplete
        job.category_breakdown = breakdown
        job.completed_at = datetime.now(timezone.utc)

        if errors and len(errors) == len(categories):
            job.status = "failed"
            job.error_message = "; ".join(errors)
        elif errors:
            job.status = "partial_failed"
            job.error_message = "; ".join(errors)
        else:
            job.status = "completed"
            job.error_message = None

        await db.commit()
        await db.refresh(job)
        return job

    async def _persist_facility(
        self,
        db: AsyncSession,
        norm: NormalizedFacility,
        val,
    ) -> Tuple[str, bool]:
        """Upsert facility by (osm_type, osm_id) and run secondary proximity duplicate detection."""
        now = datetime.now(timezone.utc)
        existing_res = await db.execute(
            select(TransportFacility).where(
                TransportFacility.osm_type == norm.osm_type,
                TransportFacility.osm_id == norm.osm_id,
            )
        )
        existing = existing_res.scalars().first()
        resolved_district = val.resolved_district or norm.district

        if existing:
            # Update OSM attributes while preserving any higher-trust verification status
            existing.name = norm.name
            existing.name_normalized = norm.name_normalized
            existing.local_name = norm.local_name
            existing.alt_name = norm.alt_name
            existing.transport_category = norm.transport_category
            existing.facility_type = norm.facility_type
            existing.latitude = float(norm.latitude)
            existing.longitude = float(norm.longitude)
            existing.geom_geojson = norm.geom_geojson
            existing.address = norm.address
            existing.district = resolved_district
            existing.city = norm.city
            existing.operator = norm.operator
            existing.network = norm.network
            existing.accessibility_info = norm.accessibility_info
            existing.osm_tags = norm.osm_tags
            existing.osm_version = norm.osm_version
            existing.osm_changeset = norm.osm_changeset
            existing.last_osm_update_timestamp = norm.last_osm_update_timestamp
            existing.last_imported_timestamp = now
            existing.data_quality_score = val.data_quality_score
            existing.data_quality_status = val.data_quality_status
            existing.quality_issues = val.issues
            existing.is_within_kerala = val.is_within_kerala
            if norm.stop_code:
                existing.stop_code = norm.stop_code
            if existing.verification_status not in ("operator_verified", "admin_verified", "community_reported"):
                existing.verification_status = val.verification_status

            if is_postgis_enabled():
                await db.flush()
                await db.execute(
                    text(
                        "UPDATE transport_facilities "
                        "SET geom = ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography "
                        "WHERE id = :fid"
                    ),
                    {"lon": existing.longitude, "lat": existing.latitude, "fid": existing.id},
                )
            return "updated", False

        # Secondary geographical duplicate check within ~0.0005 deg (~55m) bounding box
        lat = float(norm.latitude)
        lon = float(norm.longitude)
        delta = 0.0006
        cand_res = await db.execute(
            select(TransportFacility)
            .where(
                TransportFacility.transport_category == norm.transport_category,
                TransportFacility.latitude.between(lat - delta, lat + delta),
                TransportFacility.longitude.between(lon - delta, lon + delta),
            )
            .limit(25)
        )
        candidates = cand_res.scalars().all()
        dup_match = self.deduplicator.find_possible_geographical_duplicate(norm, candidates)

        facility = TransportFacility(
            id=uuid.uuid4(),
            osm_type=norm.osm_type,
            osm_id=norm.osm_id,
            name=norm.name,
            name_normalized=norm.name_normalized,
            local_name=norm.local_name,
            alt_name=norm.alt_name,
            transport_category=norm.transport_category,
            facility_type=norm.facility_type,
            latitude=lat,
            longitude=lon,
            geom_geojson=norm.geom_geojson,
            address=norm.address,
            district=resolved_district,
            city=norm.city,
            operator=norm.operator,
            network=norm.network,
            accessibility_info=norm.accessibility_info,
            source=norm.source,
            osm_tags=norm.osm_tags,
            osm_version=norm.osm_version,
            osm_changeset=norm.osm_changeset,
            last_osm_update_timestamp=norm.last_osm_update_timestamp,
            last_imported_timestamp=now,
            verification_status=val.verification_status,
            data_quality_status=val.data_quality_status,
            data_quality_score=val.data_quality_score,
            quality_issues=val.issues,
            is_within_kerala=val.is_within_kerala,
            possible_duplicate_of_id=dup_match.candidate_id if dup_match else None,
            duplicate_review_status="flagged" if dup_match else "none",
            stop_code=norm.stop_code,
        )
        db.add(facility)
        await db.flush()

        if is_postgis_enabled():
            await db.execute(
                text(
                    "UPDATE transport_facilities "
                    "SET geom = ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography "
                    "WHERE id = :fid"
                ),
                {"lon": facility.longitude, "lat": facility.latitude, "fid": facility.id},
            )

        return "inserted", dup_match is not None

    async def _persist_stop_area_relationships(
        self, db: AsyncSession, relations: List[ParsedOsmElement]
    ) -> int:
        """Create FacilityRelationship rows ONLY from explicit OSM stop_area relations."""
        linked = 0
        for rel in relations:
            parent_res = await db.execute(
                select(TransportFacility).where(
                    TransportFacility.osm_type == "relation",
                    TransportFacility.osm_id == rel.osm_id,
                )
            )
            parent = parent_res.scalars().first()
            if not parent:
                continue

            for member in rel.members:
                mtype = member.get("type")
                mref = member.get("ref")
                if not mtype or mref is None:
                    continue
                child_res = await db.execute(
                    select(TransportFacility).where(
                        TransportFacility.osm_type == str(mtype),
                        TransportFacility.osm_id == int(mref),
                    )
                )
                child = child_res.scalars().first()
                if not child or child.id == parent.id:
                    continue

                rel_type = f"stop_area_{member.get('role') or 'member'}"
                exists_res = await db.execute(
                    select(FacilityRelationship).where(
                        FacilityRelationship.parent_facility_id == parent.id,
                        FacilityRelationship.child_facility_id == child.id,
                        FacilityRelationship.relationship_type == rel_type,
                    )
                )
                if not exists_res.scalars().first():
                    db.add(
                        FacilityRelationship(
                            id=uuid.uuid4(),
                            parent_facility_id=parent.id,
                            child_facility_id=child.id,
                            relationship_type=rel_type,
                            source="osm_relation",
                            osm_relation_id=rel.osm_id,
                            metadata_json={"role": member.get("role", "")},
                        )
                    )
                    linked += 1
        return linked


def schedule_background_import(job_id: uuid.UUID, *, bypass_cache: bool = False) -> asyncio.Task:
    """Launch an OsmImportJob asynchronously so admin API requests return immediately."""

    async def _runner():
        async with async_session_maker() as session:
            res = await session.execute(select(OsmImportJob).where(OsmImportJob.id == job_id))
            job = res.scalars().first()
            if not job:
                return
            pipeline = OsmIngestionPipeline()
            await pipeline.execute_job(session, job, bypass_cache=bypass_cache)

    task = asyncio.create_task(_runner())
    _ACTIVE_IMPORT_TASKS.add(task)
    task.add_done_callback(_ACTIVE_IMPORT_TASKS.discard)
    return task


async def run_scheduled_kerala_sync() -> None:
    """Periodic background scheduler loop when AUTO_SYNC_ENABLED=true."""
    interval_seconds = max(1, settings.AUTO_SYNC_INTERVAL_HOURS) * 3600
    while True:
        try:
            async with async_session_maker() as session:
                pipeline = OsmIngestionPipeline()
                job = await pipeline.create_import_job(
                    session,
                    scope="kerala",
                    categories=list(TRANSPORT_CATEGORIES.keys()),
                    is_scheduled=True,
                )
                await pipeline.execute_job(session, job, bypass_cache=True)
        except asyncio.CancelledError:
            break
        except Exception as exc:
            logger.error("Scheduled Kerala OSM sync failed: %s", exc)
        await asyncio.sleep(interval_seconds)
