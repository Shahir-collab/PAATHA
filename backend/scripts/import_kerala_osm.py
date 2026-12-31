"""
CLI runner to extract Kerala or district-level transport infrastructure from OpenStreetMap
via Overpass API and optionally export GeoJSON/CSV samples.

Examples:
  python -m scripts.import_kerala_osm --scope district --district Ernakulam
  python -m scripts.import_kerala_osm --scope kerala --categories bus railway metro ferry airport taxi parking_interchange
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
from typing import List, Optional

from sqlalchemy import select

from app.core.database import async_session_maker, init_db
from app.models.transport_infrastructure import TransportFacility
from app.osm.exporter import FacilityExporter
from app.osm.pipeline import OsmIngestionPipeline
from app.osm.queries import TRANSPORT_CATEGORIES


async def run_import(
    *,
    scope: str,
    district: Optional[str],
    city: Optional[str],
    categories: Optional[List[str]],
    export_geojson: Optional[str],
    bypass_cache: bool,
) -> None:
    await init_db()
    async with async_session_maker() as db:
        pipeline = OsmIngestionPipeline()
        await pipeline.sync_boundaries_to_db(db)

        job = await pipeline.create_import_job(
            db,
            scope=scope,
            district=district,
            city=city,
            categories=categories or list(TRANSPORT_CATEGORIES.keys()),
        )
        print(f"Started OsmImportJob {job.id} (scope={scope}, district={job.district}, categories={job.categories})")
        completed = await pipeline.execute_job(db, job, bypass_cache=bypass_cache)
        print(
            f"Finished status={completed.status} | fetched={completed.total_fetched} | "
            f"inserted={completed.inserted_count} | updated={completed.updated_count} | "
            f"duplicates_flagged={completed.duplicate_flagged_count} | "
            f"invalid_rejected={completed.invalid_rejected_count} | incomplete={completed.incomplete_count}"
        )
        if completed.error_message:
            print("Errors:", completed.error_message)

        if export_geojson:
            q = select(TransportFacility).where(TransportFacility.is_active == True)
            if job.district:
                q = q.where(TransportFacility.district == job.district)
            rows = (await db.execute(q.limit(10000))).scalars().all()
            payload = FacilityExporter().to_geojson(
                rows, filters={"scope": scope, "district": job.district}
            )
            out_path = Path(export_geojson)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Exported {len(rows)} GeoJSON features to {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Import Kerala OSM transport infrastructure via Overpass API")
    parser.add_argument("--scope", default="district", choices=["kerala", "district", "city"])
    parser.add_argument("--district", default="Ernakulam", help="District name/code when scope=district")
    parser.add_argument("--city", default=None, help="City name when scope=city")
    parser.add_argument("--categories", nargs="+", default=None, help="Categories to query")
    parser.add_argument("--export-geojson", default=None, help="Optional GeoJSON export path")
    parser.add_argument("--bypass-cache", action="store_true")
    args = parser.parse_args()

    asyncio.run(
        run_import(
            scope=args.scope,
            district=args.district if args.scope == "district" else None,
            city=args.city,
            categories=args.categories,
            export_geojson=args.export_geojson,
            bypass_cache=args.bypass_cache,
        )
    )


if __name__ == "__main__":
    main()
