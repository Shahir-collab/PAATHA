from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.route import Route
from app.models.service import Service
from app.models.stop import Stop
from app.models.transport_infrastructure import TransportFacility

router = APIRouter()


@router.get("/")
async def search_all(
    q: str = Query(..., min_length=1),
    type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Unified search across transport facilities, stops, routes, and scheduled services."""
    term = q.strip()
    results = {"facilities": [], "stops": [], "routes": [], "services": []}

    if not type or type == "facilities":
        fac_rows = (
            await db.execute(
                select(TransportFacility)
                .where(
                    TransportFacility.is_active == True,
                    or_(
                        TransportFacility.name.ilike(f"%{term}%"),
                        TransportFacility.local_name.ilike(f"%{term}%"),
                        TransportFacility.district.ilike(f"%{term}%"),
                        TransportFacility.city.ilike(f"%{term}%"),
                    ),
                )
                .order_by(TransportFacility.data_quality_score.desc())
                .limit(15)
            )
        ).scalars().all()
        results["facilities"] = [
            {
                "id": str(f.id),
                "name": f.name,
                "local_name": f.local_name,
                "transport_category": f.transport_category,
                "facility_type": f.facility_type,
                "district": f.district,
                "latitude": f.latitude,
                "longitude": f.longitude,
            }
            for f in fac_rows
        ]

    if not type or type == "stops":
        stop_rows = (
            await db.execute(
                select(Stop)
                .where(
                    Stop.active == True,
                    or_(
                        Stop.name.ilike(f"%{term}%"),
                        Stop.name_ml.ilike(f"%{term}%"),
                        Stop.district.ilike(f"%{term}%"),
                    ),
                )
                .limit(15)
            )
        ).scalars().all()
        results["stops"] = [
            {
                "id": str(s.id),
                "name": s.name,
                "name_ml": s.name_ml,
                "district": s.district,
                "landmark": s.landmark,
                "latitude": s.latitude,
                "longitude": s.longitude,
            }
            for s in stop_rows
        ]

    if not type or type == "routes":
        route_rows = (
            await db.execute(
                select(Route)
                .where(
                    Route.active == True,
                    or_(
                        Route.name.ilike(f"%{term}%"),
                        Route.origin.ilike(f"%{term}%"),
                        Route.destination.ilike(f"%{term}%"),
                    ),
                )
                .limit(15)
            )
        ).scalars().all()
        results["routes"] = [
            {
                "id": str(r.id),
                "name": r.name,
                "mode": r.mode,
                "origin": r.origin,
                "destination": r.destination,
                "distance_km": r.distance_km,
            }
            for r in route_rows
        ]

    if not type or type == "services":
        svc_rows = (
            await db.execute(
                select(Service)
                .where(
                    Service.active == True,
                    or_(
                        Service.service_name.ilike(f"%{term}%"),
                        Service.origin.ilike(f"%{term}%"),
                        Service.destination.ilike(f"%{term}%"),
                    ),
                )
                .limit(15)
            )
        ).scalars().all()
        results["services"] = [
            {
                "id": str(sv.id),
                "service_name": sv.service_name,
                "bus_type": sv.bus_type.value if sv.bus_type else "ORDINARY",
                "origin": sv.origin,
                "destination": sv.destination,
                "via_text": sv.via_text,
                "departure_time": sv.departure_time.strftime("%H:%M") if sv.departure_time else None,
                "data_source": sv.data_source.value if sv.data_source else "SCHEDULED",
            }
            for sv in svc_rows
        ]

    return results
