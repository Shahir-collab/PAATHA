from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.core.database import get_db
from app.core.database import get_db
from app.models.stop import Stop
from app.models.route import Route
from app.models.service import Service
from sqlalchemy import or_

router = APIRouter()

DEMO_STOPS = [
    {"id": "s1", "name": "Palakkad KSRTC Bus Stand", "name_ml": "പാലക്കാട് കെ.എസ്.ആർ.ടി.സി", "district": "Palakkad", "landmark": "Central Stadium"},
    {"id": "s2", "name": "Thrissur Sakthan Stand", "name_ml": "തൃശ്ശൂർ ശക്തൻ സ്റ്റാൻഡ്", "district": "Thrissur", "landmark": "Sakthan Thampuran Nagar"},
    {"id": "s3", "name": "Vytila Mobility Hub Ernakulam", "name_ml": "വൈറ്റില മൊബിലിറ്റി ഹബ്ബ്", "district": "Ernakulam", "landmark": "NH Bypass Vyttila"},
    {"id": "s4", "name": "Thiruvananthapuram Thampanoor", "name_ml": "തമ്പാനൂർ തിരുവനന്തപുരം", "district": "Thiruvananthapuram", "landmark": "Central Railway Station opposite"},
    {"id": "s5", "name": "Kozhikode New Bus Stand", "name_ml": "കോഴിക്കോട് പുതിയ ബസ് സ്റ്റാന്റ്", "district": "Kozhikode", "landmark": "Mavoor Road"},
    {"id": "s6", "name": "Kottayam KSRTC Station", "name_ml": "കോട്ടയം കെ.എസ്.ആർ.ടി.സി", "district": "Kottayam", "landmark": "Baker Junction"},
]

DEMO_SERVICES = [
    {"id": "b1", "display_id": "KL-15-A-1001", "service_name": "Palakkad - Trivandrum Swift Super Fast", "bus_type": "SWIFT", "origin": "Palakkad", "destination": "Trivandrum", "via_text": "Thrissur, Ernakulam, Alappuzha", "departure_time": "06:30 AM", "data_source": "LIVE", "speed": 42, "confidence_level": "HIGH"},
    {"id": "b2", "display_id": "KL-15-A-2045", "service_name": "Thrissur - Kozhikode Low Floor AC", "bus_type": "LOW_FLOOR_AC", "origin": "Thrissur", "destination": "Kozhikode", "via_text": "Kunnamkulam, Kuttippuram", "departure_time": "08:15 AM", "data_source": "LIVE", "speed": 38, "confidence_level": "HIGH"},
    {"id": "b3", "display_id": "KL-15-A-3312", "service_name": "Ernakulam - Sulthan Bathery Garuda AC", "bus_type": "GARUDA", "origin": "Ernakulam", "destination": "Sulthan Bathery", "via_text": "Thrissur, Perinthalmanna, Calicut", "departure_time": "09:00 PM", "data_source": "SCHEDULED", "speed": 0, "confidence_level": "MEDIUM"},
    {"id": "b4", "display_id": "KL-15-A-4109", "service_name": "Guruvayur - Pathanamthitta Fast Passenger", "bus_type": "FAST", "origin": "Guruvayur", "destination": "Pathanamthitta", "via_text": "Thrissur, Kottayam, Tiruvalla", "departure_time": "07:45 AM", "data_source": "LIVE", "speed": 35, "confidence_level": "HIGH"},
]

DEMO_ROUTES = [
    {"id": "r1", "name": "NH-544 Palakkad - Ernakulam Corridor", "origin": "Palakkad", "destination": "Ernakulam", "via_text": "Thrissur, Chalakudy, Angamaly", "distance_km": 142.5},
    {"id": "r2", "name": "MC Road Trivandrum - Angamaly", "origin": "Trivandrum", "destination": "Angamaly", "via_text": "Kottayam, Muvattupuzha", "distance_km": 240.0},
    {"id": "r3", "name": "Coastal Highway Ernakulam - Kozhikode", "origin": "Ernakulam", "destination": "Kozhikode", "via_text": "Kodungallur, Ponnani", "distance_km": 178.0},
]

@router.get("/")
async def search_all(
    q: str = Query(..., min_length=1),
    type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Unified search across stops, routes, services with rich demo fallback."""
    results = {"stops": [], "routes": [], "services": []}
    q_lower = q.lower().strip()
    
    # 1. Search Stops
    if not type or type == "stops":
        try:
            stops_res = await db.execute(select(Stop).where(or_(Stop.name.ilike(f"%{q}%"), Stop.name_ml.ilike(f"%{q}%"))).limit(10))
            stops_list = stops_res.scalars().all()
            results["stops"] = [s.__dict__ for s in stops_list]
        except Exception:
            results["stops"] = []
            
        if not results["stops"]:
            results["stops"] = [
                s for s in DEMO_STOPS 
                if q_lower in s["name"].lower() or (s.get("name_ml") and q_lower in s["name_ml"].lower()) or q_lower in s["district"].lower()
            ]

    # 2. Search Routes
    if not type or type == "routes":
        try:
            routes_res = await db.execute(select(Route).where(or_(Route.name.ilike(f"%{q}%"), Route.origin.ilike(f"%{q}%"), Route.destination.ilike(f"%{q}%"))).limit(10))
            routes_list = routes_res.scalars().all()
            results["routes"] = [r.__dict__ for r in routes_list]
        except Exception:
            results["routes"] = []

        if not results["routes"]:
            results["routes"] = [
                r for r in DEMO_ROUTES
                if q_lower in r["name"].lower() or q_lower in r["origin"].lower() or q_lower in r["destination"].lower()
            ]

    # 3. Search Services
    if not type or type == "services":
        try:
            services_res = await db.execute(select(Service).where(or_(Service.service_name.ilike(f"%{q}%"), Service.origin.ilike(f"%{q}%"), Service.destination.ilike(f"%{q}%"))).limit(10))
            services_list = services_res.scalars().all()
            results["services"] = [s.__dict__ for s in services_list]
        except Exception:
            results["services"] = []

        if not results["services"]:
            results["services"] = [
                s for s in DEMO_SERVICES
                if q_lower in s["service_name"].lower() or q_lower in s["origin"].lower() or q_lower in s["destination"].lower() or q_lower in s["bus_type"].lower()
            ]
            
    return results

