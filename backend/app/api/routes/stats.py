from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.models.bus import VirtualBus, BusService
from app.models.stop import Stop
from app.models.route import Route
from app.models.journey import Journey

router = APIRouter()

DISTRICTS = [
    {"id": "TVM", "name": "Thiruvananthapuram"},
    {"id": "KLM", "name": "Kollam"},
    {"id": "PTA", "name": "Pathanamthitta"},
    {"id": "ALP", "name": "Alappuzha"},
    {"id": "KTM", "name": "Kottayam"},
    {"id": "IDK", "name": "Idukki"},
    {"id": "EKM", "name": "Ernakulam"},
    {"id": "TCR", "name": "Thrissur"},
    {"id": "PKD", "name": "Palakkad"},
    {"id": "MPM", "name": "Malappuram"},
    {"id": "KKD", "name": "Kozhikode"},
    {"id": "WYD", "name": "Wayanad"},
    {"id": "KNR", "name": "Kannur"},
    {"id": "KGD", "name": "Kasaragod"}
]

@router.get("/")
async def get_district_stats():
    """Return district-wise operational stats."""
    # Mock data for districts based on CSV static requirements
    stats = []
    for d in DISTRICTS:
        stats.append({
            "district": d["name"],
            "buses_in_service": 100,
            "schedules": 250,
            "effective_km_lakh": 1.5,
            "passengers_lakh": 0.5
        })
    return {"districts": stats, "totals": {
        "buses_in_service": 1400,
        "schedules": 3500,
        "effective_km_lakh": 21.0,
        "passengers_lakh": 7.0
    }}

@router.get("/system")
async def get_system_stats(db: AsyncSession = Depends(get_db)):
    """Return current system stats."""
    # This would typically use COUNT queries, simplified here
    active_vb = await db.execute(select(func.count(VirtualBus.id)).where(VirtualBus.is_active == True))
    active_j = await db.execute(select(func.count(Journey.id)).where(Journey.status == "ACTIVE"))
    total_serv = await db.execute(select(func.count(BusService.id)))
    total_stops = await db.execute(select(func.count(Stop.id)))
    total_routes = await db.execute(select(func.count(Route.id)))
    
    return {
        "active_virtual_buses": active_vb.scalar() or 0,
        "active_journeys": active_j.scalar() or 0,
        "active_contributors": 0, # Would compute distinct users in active journeys
        "total_services": total_serv.scalar() or 0,
        "total_stops": total_stops.scalar() or 0,
        "total_routes": total_routes.scalar() or 0
    }
