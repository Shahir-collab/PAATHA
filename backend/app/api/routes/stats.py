from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.bus import BusService, VirtualBus
from app.models.journey import Journey
from app.models.route import Route
from app.models.stop import Stop
from app.models.transport_infrastructure import TransportFacility
from app.services.gtfs_importer import KeralaDatasetImporter

router = APIRouter()


@router.get("/districts")
async def get_district_stats():
    """Return real KSRTC district-wise operational performance stats from dataset."""
    rows = KeralaDatasetImporter().read_ksrtc_district_performance()
    totals = {
        "buses_in_service": sum(r["buses_in_service"] for r in rows),
        "schedules": sum(r["schedules"] for r in rows),
        "effective_km_lakh": round(sum(r["effective_km_lakh"] for r in rows), 2),
        "passengers_lakh": round(sum(r["passengers_lakh"] for r in rows), 2),
    }
    return {"districts": rows, "totals": totals}


@router.get("/system")
async def get_system_stats(db: AsyncSession = Depends(get_db)):
    """Return live platform and transport infrastructure counts."""
    active_vb = (await db.execute(select(func.count(VirtualBus.id)).where(VirtualBus.is_active == True))).scalar() or 0
    active_j = (await db.execute(select(func.count(Journey.id)).where(Journey.status == "ACTIVE"))).scalar() or 0
    total_serv = (await db.execute(select(func.count(BusService.id)))).scalar() or 0
    total_stops = (await db.execute(select(func.count(Stop.id)))).scalar() or 0
    total_routes = (await db.execute(select(func.count(Route.id)))).scalar() or 0
    total_facilities = (
        await db.execute(select(func.count(TransportFacility.id)).where(TransportFacility.is_active == True))
    ).scalar() or 0

    return {
        "active_virtual_buses": active_vb,
        "active_journeys": active_j,
        "total_services": total_serv,
        "total_stops": total_stops,
        "total_routes": total_routes,
        "total_transport_facilities": total_facilities,
    }
