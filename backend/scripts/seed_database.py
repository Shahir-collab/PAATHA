"""
Seed PAATHA PostgreSQL database with:
1. Verified Kerala State + 14 District OSM administrative boundaries
2. Default Admin & Operator accounts (configurable via env)
3. Provided Kerala seed, KMRL Metro, Kochi Transport, and optional KSRTC GTFS datasets
"""

from __future__ import annotations

import argparse
import asyncio
import uuid

from sqlalchemy import select

from app.core.config import settings
from app.core.database import async_session_maker, init_db
from app.core.security import hash_password
from app.models.user import User
from app.osm.pipeline import OsmIngestionPipeline
from app.services.gtfs_importer import KeralaDatasetImporter


async def seed_all(*, include_ksrtc_gtfs: bool = False, ksrtc_max_stops: int = 5000) -> None:
    await init_db()
    async with async_session_maker() as db:
        pipeline = OsmIngestionPipeline()
        boundaries_count = await pipeline.sync_boundaries_to_db(db)
        print(f"Synced verified OSM boundaries to DB: {boundaries_count}")

        # Bootstrap Admin & Operator users
        for email, pwd, role, name in [
            (settings.ADMIN_BOOTSTRAP_EMAIL, settings.ADMIN_BOOTSTRAP_PASSWORD, "admin", "PAATHA System Admin"),
            ("operator@paatha.org", "Operator123!", "operator_admin", "KSRTC / KMRL Operator Admin"),
        ]:
            existing = (await db.execute(select(User).where(User.email == email))).scalars().first()
            if not existing:
                db.add(
                    User(
                        id=uuid.uuid4(),
                        name=name,
                        email=email,
                        password_hash=hash_password(pwd),
                        role=role,
                        is_guest=False,
                    )
                )
                print(f"Created bootstrap {role}: {email}")
        await db.commit()

        importer = KeralaDatasetImporter()
        seed_res = await importer.import_seed_and_depots(db)
        print("Seed & Depots imported:", seed_res)

        kmrl_res = await importer.import_gtfs_feed(db, "KMRLOpenData", max_stops=500, max_routes=100)
        print("KMRL OpenData GTFS imported:", kmrl_res)

        kochi_res = await importer.import_gtfs_feed(db, "KochiTransport", max_stops=5000, max_routes=1000)
        print("KochiTransport GTFS imported:", kochi_res)

        if include_ksrtc_gtfs:
            ksrtc_res = await importer.import_gtfs_feed(
                db, "kerala-ksrtc", max_stops=ksrtc_max_stops, max_routes=2000
            )
            print("Kerala KSRTC GTFS imported:", ksrtc_res)


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed PAATHA database with Kerala boundaries and GTFS feeds")
    parser.add_argument("--include-ksrtc", action="store_true", help="Also import Kerala KSRTC GTFS stops/routes")
    parser.add_argument("--ksrtc-max-stops", type=int, default=5000)
    args = parser.parse_args()
    asyncio.run(seed_all(include_ksrtc_gtfs=args.include_ksrtc, ksrtc_max_stops=args.ksrtc_max_stops))


if __name__ == "__main__":
    main()
