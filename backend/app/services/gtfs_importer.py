"""
GTFS & Kerala Transport Dataset Importer.
Imports the local Kerala datasets (`data/KMRLOpenData`, `data/KochiTransport`, `data/kerala-ksrtc`,
`data/ksrtc_data_sets_11.xls`, `data/priyadarshini-*.csv`, `paatha/data/seed/*`, `paatha/data/raw/*`)
with strict source provenance and batch efficiency.
"""

from __future__ import annotations

import csv
import json
import logging
from datetime import datetime, time
from pathlib import Path
from typing import Any, Dict, List, Optional
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.depot import Depot
from app.models.enums import BusTypeEnum, DataSourceEnum
from app.models.route import Route
from app.models.route_stop import RouteStop
from app.models.service import Service
from app.models.srs_domain import Operator
from app.models.stop import Stop
from app.osm.boundaries import boundary_manager

logger = logging.getLogger(__name__)


def resolve_gtfs_data_dir() -> Path:
    candidates = [
        Path(settings.GTFS_DATA_DIR),
        Path(__file__).resolve().parents[4] / "data",  # PAATHA V1.1/data
        Path(__file__).resolve().parents[3] / "data",  # paatha/data
    ]
    for p in candidates:
        if p.exists():
            return p
    return candidates[0]


def resolve_seed_data_dir() -> Path:
    candidates = [
        Path(__file__).resolve().parents[3] / "data" / "seed",  # paatha/data/seed
        Path("data/seed"),
    ]
    for p in candidates:
        if p.exists():
            return p
    return candidates[0]


def resolve_raw_data_dir() -> Path:
    candidates = [
        Path(__file__).resolve().parents[3] / "data" / "raw",  # paatha/data/raw
        Path("data/raw"),
    ]
    for p in candidates:
        if p.exists():
            return p
    return candidates[0]


def _gtfs_route_type_to_mode(route_type: Optional[str], agency_name: str = "") -> str:
    rt = str(route_type or "").strip()
    agency_l = agency_name.lower()
    if "boat" in agency_l or "ferry" in agency_l or "water" in agency_l or rt == "4":
        return "ferry"
    if rt == "1" or "metro" in agency_l:
        return "metro"
    if rt == "2" or "rail" in agency_l:
        return "railway"
    return "bus"


def _parse_hhmm(raw: str) -> time:
    try:
        parts = [int(x) for x in raw.strip().split(":")]
        return time(hour=parts[0] % 24, minute=parts[1] if len(parts) > 1 else 0)
    except Exception:
        return time(8, 0)


class KeralaDatasetImporter:
    """Loads seed datasets and GTFS feeds into PAATHA relational tables cleanly."""

    async def import_seed_and_depots(self, db: AsyncSession) -> Dict[str, int]:
        seed_dir = resolve_seed_data_dir()
        counts = {"operators": 0, "depots": 0, "stops": 0, "routes": 0, "services": 0}

        # Ensure baseline Kerala operators exist
        baseline_operators = [
            ("Kerala State Road Transport Corporation", "KSRTC", "state_bus", True, False),
            ("Kochi Metro Rail Limited", "KMRL", "metro", False, True),
            ("Kochi Water Metro Limited", "KWML", "ferry", False, True),
            ("Kochi City & Private Bus Network", "KOCHI_BUS", "private_bus", False, False),
            ("Southern Railway (Kerala Division)", "IR_SR", "railway", False, False),
        ]
        op_map: Dict[str, Operator] = {}
        for name, code, otype, live, tkt in baseline_operators:
            res = await db.execute(select(Operator).where(Operator.name == name))
            op = res.scalars().first()
            if not op:
                op = Operator(
                    id=uuid.uuid4(),
                    name=name,
                    short_code=code,
                    operator_type=otype,
                    verification_status="operator_verified",
                    supports_live_tracking=live,
                    supports_ticketing=tkt,
                )
                db.add(op)
                counts["operators"] += 1
            op_map[code] = op
        await db.flush()

        # Depots
        depots_file = seed_dir / "demo_depots.json"
        depot_by_name: Dict[str, Depot] = {}
        if depots_file.exists():
            depots_data = json.loads(depots_file.read_text(encoding="utf-8"))
            for row in depots_data:
                res = await db.execute(select(Depot).where(Depot.name == row["name"]))
                dep = res.scalars().first()
                if not dep:
                    dep = Depot(
                        id=uuid.uuid4(),
                        name=row["name"],
                        district=row.get("district", "Kerala"),
                        phone=row.get("phone"),
                        latitude=row.get("latitude"),
                        longitude=row.get("longitude"),
                    )
                    db.add(dep)
                    counts["depots"] += 1
                depot_by_name[row["name"].lower()] = dep
            await db.flush()

        # Seed stops
        stops_file = seed_dir / "demo_stops.json"
        stop_by_name: Dict[str, Stop] = {}
        if stops_file.exists():
            stops_data = json.loads(stops_file.read_text(encoding="utf-8"))
            for row in stops_data:
                res = await db.execute(select(Stop).where(Stop.name == row["name"]))
                st = res.scalars().first()
                if not st:
                    lat = float(row["latitude"])
                    lon = float(row["longitude"])
                    district = row.get("district") or boundary_manager.resolve_district(lat, lon)
                    st = Stop(
                        id=uuid.uuid4(),
                        name=row["name"],
                        name_ml=row.get("name_ml"),
                        latitude=lat,
                        longitude=lon,
                        geofence_radius=float(row.get("geofence_radius", 150.0)),
                        district=district,
                        stop_type=row.get("stop_type", "bus_stop"),
                        source="SEED",
                    )
                    db.add(st)
                    counts["stops"] += 1
                stop_by_name[row["name"].lower()] = st
            await db.flush()

        # Seed routes
        routes_file = seed_dir / "demo_routes.json"
        if routes_file.exists():
            routes_data = json.loads(routes_file.read_text(encoding="utf-8"))
            for row in routes_data:
                res = await db.execute(select(Route).where(Route.name == row["name"]))
                rt = res.scalars().first()
                if not rt:
                    rt = Route(
                        id=uuid.uuid4(),
                        name=row["name"],
                        mode="bus",
                        operator_id=op_map["KSRTC"].id,
                        origin=row["origin"],
                        destination=row["destination"],
                        via_text=row.get("via_text"),
                        distance_km=row.get("distance_km"),
                        base_fare_inr=float(row.get("base_fare_inr", 45.0)),
                        source="SEED",
                    )
                    db.add(rt)
                    await db.flush()
                    counts["routes"] += 1
                    for stop_entry in row.get("stops", []):
                        st = stop_by_name.get(stop_entry["name"].lower())
                        if st:
                            db.add(
                                RouteStop(
                                    id=uuid.uuid4(),
                                    route_id=rt.id,
                                    stop_id=st.id,
                                    sequence=int(stop_entry["sequence"]),
                                )
                            )

        # Seed services
        services_file = seed_dir / "demo_services.json"
        if services_file.exists():
            services_data = json.loads(services_file.read_text(encoding="utf-8"))
            for row in services_data:
                res = await db.execute(
                    select(Service).where(
                        Service.service_name == row["service_name"],
                        Service.origin == row["origin"],
                        Service.destination == row["destination"],
                    )
                )
                if res.scalars().first():
                    continue
                raw_type = row.get("bus_type", "ORDINARY").upper().replace(" ", "_")
                bus_type = BusTypeEnum[raw_type] if raw_type in BusTypeEnum.__members__ else BusTypeEnum.ORDINARY
                depot = depot_by_name.get((row.get("depot") or "").lower())
                db.add(
                    Service(
                        id=uuid.uuid4(),
                        service_name=row["service_name"],
                        bus_type=bus_type,
                        bus_type_original=row.get("bus_type_original"),
                        origin=row["origin"],
                        destination=row["destination"],
                        via_text=row.get("via_text"),
                        depot_id=depot.id if depot else None,
                        departure_time=_parse_hhmm(row.get("departure_time", "08:00")),
                        scheduled_arrival=_parse_hhmm(row["arrival_time"]) if row.get("arrival_time") else None,
                        reservation_available=bool(row.get("reservation_available", False)),
                        is_return=bool(row.get("is_return", False)),
                        data_source=DataSourceEnum.SCHEDULED,
                    )
                )
                counts["services"] += 1

        await db.commit()
        return counts

    async def import_gtfs_feed(
        self,
        db: AsyncSession,
        feed_folder_name: str,
        *,
        max_stops: int = 5000,
        max_routes: int = 1000,
    ) -> Dict[str, Any]:
        """
        Import a GTFS directory from `data/<feed_folder_name>` into PAATHA stops and routes.
        Preserves translations (`translations.txt` Malayalam names), wheelchair_boarding, and source tags.
        """
        gtfs_root = resolve_gtfs_data_dir() / feed_folder_name
        if not gtfs_root.exists():
            return {"feed": feed_folder_name, "error": f"Feed directory not found: {gtfs_root}"}

        # 1. Load agencies
        agencies: Dict[str, str] = {}
        agency_path = gtfs_root / "agency.txt"
        if agency_path.exists():
            with open(agency_path, "r", encoding="utf-8-sig", errors="replace") as fh:
                for row in csv.DictReader(fh):
                    agencies[row.get("agency_id", "")] = row.get("agency_name", feed_folder_name)

        # 2. Load translations (e.g. KMRLOpenData Malayalam station names)
        ml_translations: Dict[str, str] = {}
        trans_path = gtfs_root / "translations.txt"
        if trans_path.exists():
            with open(trans_path, "r", encoding="utf-8-sig", errors="replace") as fh:
                for row in csv.DictReader(fh):
                    if row.get("table_name") == "stops" and row.get("language") == "ml":
                        key = row.get("record_id") or row.get("field_value") or ""
                        if key and row.get("translation"):
                            ml_translations[key] = row["translation"].strip()

        # 3. Import stops (up to max_stops)
        stops_imported = 0
        stops_path = gtfs_root / "stops.txt"
        if stops_path.exists():
            existing_res = await db.execute(
                select(Stop.gtfs_stop_id).where(Stop.source == f"GTFS:{feed_folder_name}")
            )
            existing_ids = {r[0] for r in existing_res.all() if r[0]}

            with open(stops_path, "r", encoding="utf-8-sig", errors="replace") as fh:
                reader = csv.DictReader(fh)
                batch: List[Stop] = []
                for idx, row in enumerate(reader):
                    if idx >= max_stops:
                        break
                    sid = (row.get("stop_id") or "").strip()
                    if not sid or sid in existing_ids:
                        continue
                    try:
                        lat = float(row["stop_lat"])
                        lon = float(row["stop_lon"])
                    except (KeyError, TypeError, ValueError):
                        continue
                    name = (row.get("stop_name") or "").strip() or f"Stop {sid}"
                    name_ml = ml_translations.get(sid) or ml_translations.get(name)
                    wb_raw = str(row.get("wheelchair_boarding") or "").strip()
                    wb = "yes" if wb_raw == "1" else ("no" if wb_raw == "2" else "unknown")
                    district = boundary_manager.resolve_district(lat, lon)
                    stype = "metro_station" if feed_folder_name == "KMRLOpenData" else "bus_stop"
                    batch.append(
                        Stop(
                            id=uuid.uuid4(),
                            name=name[:240],
                            name_ml=name_ml[:240] if name_ml else None,
                            stop_code=(row.get("stop_code") or "").strip()[:60] or None,
                            gtfs_stop_id=sid[:115],
                            latitude=lat,
                            longitude=lon,
                            district=district,
                            stop_type=stype,
                            wheelchair_boarding=wb,
                            source=f"GTFS:{feed_folder_name}",
                        )
                    )
                    existing_ids.add(sid)
                    if len(batch) >= 500:
                        db.add_all(batch)
                        await db.flush()
                        stops_imported += len(batch)
                        batch.clear()
                if batch:
                    db.add_all(batch)
                    await db.flush()
                    stops_imported += len(batch)

        # 4. Import routes
        routes_imported = 0
        routes_path = gtfs_root / "routes.txt"
        if routes_path.exists():
            existing_r_res = await db.execute(
                select(Route.gtfs_route_id).where(Route.source == f"GTFS:{feed_folder_name}")
            )
            existing_r_ids = {r[0] for r in existing_r_res.all() if r[0]}

            with open(routes_path, "r", encoding="utf-8-sig", errors="replace") as fh:
                reader = csv.DictReader(fh)
                batch_r: List[Route] = []
                for idx, row in enumerate(reader):
                    if idx >= max_routes:
                        break
                    rid = (row.get("route_id") or "").strip()
                    if not rid or rid in existing_r_ids:
                        continue
                    agency_name = agencies.get(row.get("agency_id", ""), feed_folder_name)
                    mode = _gtfs_route_type_to_mode(row.get("route_type"), agency_name)
                    long_name = (row.get("route_long_name") or row.get("route_short_name") or rid).strip()
                    short_name = (row.get("route_short_name") or "").strip() or None

                    # Infer origin/destination from standard "Origin - Destination" GTFS naming if available
                    parts = [p.strip() for p in long_name.replace(" to ", " - ").split("-") if p.strip()]
                    origin = parts[0][:195] if parts else long_name[:195]
                    dest = parts[-1][:195] if len(parts) > 1 else long_name[:195]

                    batch_r.append(
                        Route(
                            id=uuid.uuid4(),
                            name=long_name[:295],
                            short_name=short_name[:75] if short_name else None,
                            mode=mode,
                            gtfs_route_id=rid[:115],
                            origin=origin,
                            destination=dest,
                            via_text=agency_name[:490],
                            source=f"GTFS:{feed_folder_name}",
                        )
                    )
                    existing_r_ids.add(rid)
                    if len(batch_r) >= 300:
                        db.add_all(batch_r)
                        await db.flush()
                        routes_imported += len(batch_r)
                        batch_r.clear()
                if batch_r:
                    db.add_all(batch_r)
                    await db.flush()
                    routes_imported += len(batch_r)

        await db.commit()
        return {
            "feed": feed_folder_name,
            "stops_imported": stops_imported,
            "routes_imported": routes_imported,
        }

    def read_ksrtc_district_performance(self) -> List[Dict[str, Any]]:
        """Parse KSRTC district performance CSV + KSRTC zone Excel dataset if available."""
        raw_csv = resolve_raw_data_dir() / "ksrtc-district-wise-operational-performance.csv"
        zone_by_district: Dict[str, str] = {}

        xls_path = resolve_gtfs_data_dir() / "ksrtc_data_sets_11.xls"
        if xls_path.exists():
            try:
                import xlrd

                sh = xlrd.open_workbook(str(xls_path)).sheet_by_index(0)
                for r in range(1, sh.nrows):
                    zone = str(sh.cell_value(r, 0)).strip()
                    dist = boundary_manager.normalize_district_name(str(sh.cell_value(r, 1))) or str(
                        sh.cell_value(r, 1)
                    ).strip()
                    zone_by_district[dist] = zone
            except Exception as exc:
                logger.debug("Could not parse ksrtc_data_sets_11.xls: %s", exc)

        rows: List[Dict[str, Any]] = []
        if raw_csv.exists():
            with open(raw_csv, "r", encoding="utf-8-sig") as fh:
                for row in csv.DictReader(fh):
                    unit = row.get("Unit", "").strip()
                    if not unit or unit.lower() == "total":
                        continue
                    dist = boundary_manager.normalize_district_name(unit) or unit
                    rows.append(
                        {
                            "district": dist,
                            "ksrtc_zone": zone_by_district.get(dist, "Kerala"),
                            "buses_in_service": int(float(row.get("Buses in Service", 0) or 0)),
                            "schedules": int(float(row.get("Number of Schedules", 0) or 0)),
                            "effective_km_lakh": float(row.get("Effective KM Operated (lakh)", 0) or 0),
                            "passengers_lakh": float(row.get("Passengers (lakh)", 0) or 0),
                            "source": "KSRTC Operational Performance Dataset",
                        }
                    )
        return rows
