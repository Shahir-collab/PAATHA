"""
PAATHA Multimodal Smart Transit Journey Planner (SRS Section 5.3 & Section 6).
Supports:
- Origin & destination resolution (coordinates, stop, transport facility, or search query)
- Active verified disruption filtering & warning (FR-111, BR-011)
- Last-service-of-day warning (FR-115, AC-12)
- Monsoon mode (fewer transfers & shorter walking), Night-travel safety preference (FR-119),
  and Step-free accessibility preference (FR-124, BR-013)
- Honest confidence/fare status labels (confirmed vs estimated vs unavailable; live vs timetable vs static)
- Explicit honest "no verified route found" state with real nearby alternatives instead of fabricated routes (FR-030)
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.route import Route
from app.models.service import Service
from app.models.srs_domain import DisruptionAlert
from app.models.stop import Stop
from app.models.transport_infrastructure import TransportFacility
from app.osm.deduplicator import haversine_meters
from app.services.spatial import find_nearby_facilities


def _estimate_walk_minutes(distance_m: float) -> int:
    # Average walking speed ~4.5 km/h = 75 m/min
    return max(1, int(round(distance_m / 75.0)))


def _estimate_transit_minutes(distance_km: float, mode: str) -> int:
    speed_kmh = {
        "metro": 36.0,
        "railway": 52.0,
        "ferry": 18.0,
        "bus": 28.0,
        "taxi": 34.0,
        "auto": 26.0,
    }.get(mode, 28.0)
    return max(3, int(round((distance_km / speed_kmh) * 60.0)))


def _estimate_fare_inr(distance_km: float, mode: str) -> Tuple[Optional[float], str]:
    """Return (fare_inr, fare_status) with explicit estimate caveats (BR-002)."""
    if mode == "walk":
        return 0.0, "confirmed"
    if mode == "bus":
        return round(max(10.0, 10.0 + max(0.0, distance_km - 2.5) * 1.15), 0), "estimated"
    if mode == "metro":
        return round(min(60.0, max(10.0, 10.0 + distance_km * 2.2)), 0), "estimated"
    if mode == "railway":
        return round(max(10.0, 10.0 + distance_km * 0.65), 0), "estimated"
    if mode == "ferry":
        return round(max(10.0, 10.0 + distance_km * 1.8), 0), "estimated"
    if mode == "auto":
        return round(30.0 + max(0.0, distance_km - 1.5) * 15.0, 0), "estimated"
    if mode == "taxi":
        return round(120.0 + max(0.0, distance_km - 2.0) * 24.0, 0), "estimated"
    return None, "unavailable"


class MultimodalJourneyPlanner:
    """Computes ranked multimodal journeys grounded in real PAATHA & OSM data."""

    async def resolve_endpoint(
        self,
        db: AsyncSession,
        *,
        lat: Optional[float],
        lon: Optional[float],
        query: Optional[str],
    ) -> Optional[Dict[str, Any]]:
        if lat is not None and lon is not None:
            nearby = await find_nearby_facilities(db, lat=lat, lon=lon, radius_km=3.0, limit=5)
            nearest = nearby[0][0] if nearby else None
            return {
                "label": query or (nearest.name if nearest and nearest.name else f"{lat:.4f}, {lon:.4f}"),
                "lat": lat,
                "lon": lon,
                "district": nearest.district if nearest else None,
                "nearest_facility": nearest,
            }

        if query and query.strip():
            q = query.strip()
            fac_res = await db.execute(
                select(TransportFacility)
                .where(
                    TransportFacility.is_active == True,
                    or_(
                        TransportFacility.name.ilike(f"%{q}%"),
                        TransportFacility.local_name.ilike(f"%{q}%"),
                        TransportFacility.city.ilike(f"%{q}%"),
                        TransportFacility.district.ilike(f"%{q}%"),
                    ),
                )
                .order_by(TransportFacility.data_quality_score.desc())
                .limit(5)
            )
            fac = fac_res.scalars().first()
            if fac:
                return {
                    "label": fac.name or fac.local_name or q,
                    "lat": fac.latitude,
                    "lon": fac.longitude,
                    "district": fac.district,
                    "nearest_facility": fac,
                }

            stop_res = await db.execute(
                select(Stop)
                .where(or_(Stop.name.ilike(f"%{q}%"), Stop.name_ml.ilike(f"%{q}%"), Stop.district.ilike(f"%{q}%")))
                .limit(5)
            )
            st = stop_res.scalars().first()
            if st:
                return {
                    "label": st.name,
                    "lat": st.latitude,
                    "lon": st.longitude,
                    "district": st.district,
                    "nearest_facility": None,
                }
        return None

    async def plan_journeys(
        self,
        db: AsyncSession,
        *,
        origin_lat: Optional[float] = None,
        origin_lon: Optional[float] = None,
        origin_query: Optional[str] = None,
        dest_lat: Optional[float] = None,
        dest_lon: Optional[float] = None,
        dest_query: Optional[str] = None,
        allowed_modes: Optional[List[str]] = None,
        accessible_only: bool = False,
        monsoon_mode: bool = False,
        night_mode: bool = False,
        departure_hour: Optional[int] = None,
        sort_by: str = "recommended",
    ) -> Dict[str, Any]:
        origin = await self.resolve_endpoint(db, lat=origin_lat, lon=origin_lon, query=origin_query)
        dest = await self.resolve_endpoint(db, lat=dest_lat, lon=dest_lon, query=dest_query)

        if not origin or not dest:
            return {
                "found": False,
                "message": "Could not resolve origin or destination from available verified PAATHA locations.",
                "options": [],
                "active_disruptions": [],
                "alternatives": [],
            }

        now = datetime.now(timezone.utc)
        hour = departure_hour if departure_hour is not None else (now.hour + 5) % 24  # IST fallback approx

        # 1. Fetch active verified disruptions (FR-110, FR-111, BR-011)
        dis_res = await db.execute(
            select(DisruptionAlert).where(
                DisruptionAlert.is_active == True,
                DisruptionAlert.expires_at > now,
            )
        )
        active_disruptions = dis_res.scalars().all()
        affected_districts = {d.affected_district for d in active_disruptions if d.affected_district}
        affected_route_ids = {d.affected_route_id for d in active_disruptions if d.affected_route_id}

        total_straight_km = max(
            0.2,
            haversine_meters(origin["lat"], origin["lon"], dest["lat"], dest["lon"]) / 1000.0,
        )

        # 2. Discover nearby transport hubs near origin & destination
        origin_hubs = await find_nearby_facilities(
            db, lat=origin["lat"], lon=origin["lon"], radius_km=4.0, limit=15
        )
        dest_hubs = await find_nearby_facilities(
            db, lat=dest["lat"], lon=dest["lon"], radius_km=4.0, limit=15
        )

        # 3. Search matching routes/services in DB
        o_token = (origin["district"] or origin["label"]).split()[0]
        d_token = (dest["district"] or dest["label"]).split()[0]
        route_res = await db.execute(
            select(Route)
            .where(
                Route.active == True,
                or_(
                    (Route.origin.ilike(f"%{o_token}%") & Route.destination.ilike(f"%{d_token}%")),
                    (Route.name.ilike(f"%{o_token}%") & Route.name.ilike(f"%{d_token}%")),
                    (Route.via_text.ilike(f"%{o_token}%") & Route.destination.ilike(f"%{d_token}%")),
                ),
            )
            .limit(8)
        )
        matching_routes = route_res.scalars().all()

        service_res = await db.execute(
            select(Service)
            .where(
                Service.active == True,
                Service.origin.ilike(f"%{o_token}%"),
                Service.destination.ilike(f"%{d_token}%"),
            )
            .limit(8)
        )
        matching_services = service_res.scalars().all()

        options: List[Dict[str, Any]] = []
        allowed = set(m.lower() for m in allowed_modes) if allowed_modes else None

        last_service_warning = (
            "Late-evening departure: verify return services before boarding — last scheduled bus/ferry services may be departing soon."
            if hour >= 21 or hour < 5
            else None
        )

        disruption_warnings = [
            {
                "id": str(d.id),
                "alert_type": d.alert_type,
                "title": d.title,
                "district": d.affected_district,
                "source": d.source,
                "expires_at": d.expires_at.isoformat(),
            }
            for d in active_disruptions
            if not d.affected_district or d.affected_district in {origin.get("district"), dest.get("district")}
        ]

        def _hub_accessible(hub: Optional[TransportFacility]) -> str:
            if not hub:
                return "unknown"
            sf = (hub.accessibility_info or {}).get("step_free")
            if sf is True:
                return "step_free"
            if sf is False:
                return "not_step_free"
            return "unknown"

        # Build options from verified DB routes/services
        for rt in matching_routes:
            mode = (rt.mode or "bus").lower()
            if allowed and mode not in allowed:
                continue
            origin_hub, o_dist_m = origin_hubs[0] if origin_hubs else (None, 250.0)
            dest_hub, d_dist_m = dest_hubs[0] if dest_hubs else (None, 250.0)
            if accessible_only and _hub_accessible(origin_hub) == "not_step_free":
                continue

            route_disrupted = rt.id in affected_route_ids or (
                origin.get("district") in affected_districts or dest.get("district") in affected_districts
            )
            walk_in_min = _estimate_walk_minutes(o_dist_m)
            walk_out_min = _estimate_walk_minutes(d_dist_m)
            ride_km = rt.distance_km or round(total_straight_km * 1.18, 1)
            ride_min = _estimate_transit_minutes(ride_km, mode)
            fare, fare_status = (
                (float(rt.base_fare_inr), "estimated")
                if rt.base_fare_inr is not None
                else _estimate_fare_inr(ride_km, mode)
            )
            legs = [
                {
                    "step": 1,
                    "mode": "walk",
                    "instruction": f"Walk {int(o_dist_m)} m to {origin_hub.name or rt.origin if origin_hub else rt.origin}",
                    "duration_minutes": walk_in_min,
                    "distance_meters": int(o_dist_m),
                    "fare_inr": 0.0,
                    "fare_status": "confirmed",
                    "data_status": "static_facility",
                    "source": origin_hub.source if origin_hub else "PAATHA",
                },
                {
                    "step": 2,
                    "mode": mode,
                    "instruction": f"Take {rt.name} ({rt.origin} → {rt.destination})",
                    "route_id": str(rt.id),
                    "route_name": rt.name,
                    "via": rt.via_text,
                    "duration_minutes": ride_min,
                    "distance_meters": int(ride_km * 1000),
                    "fare_inr": fare,
                    "fare_status": fare_status,
                    "data_status": "timetable_based",
                    "source": rt.source or "PAATHA",
                    "accessibility": _hub_accessible(origin_hub),
                },
                {
                    "step": 3,
                    "mode": "walk",
                    "instruction": f"Walk {int(d_dist_m)} m to {dest['label']}",
                    "duration_minutes": walk_out_min,
                    "distance_meters": int(d_dist_m),
                    "fare_inr": 0.0,
                    "fare_status": "confirmed",
                    "data_status": "static_facility",
                    "source": dest_hub.source if dest_hub else "PAATHA",
                },
            ]
            options.append(
                {
                    "id": f"route-{rt.id}",
                    "summary": f"{mode.title()} via {rt.name}",
                    "modes": [mode],
                    "total_duration_minutes": walk_in_min + ride_min + walk_out_min,
                    "total_walking_meters": int(o_dist_m + d_dist_m),
                    "transfers": 0,
                    "estimated_fare_inr": fare,
                    "fare_status": fare_status,
                    "fare_disclaimer": "Indicative estimate; confirm with operator before travel.",
                    "data_confidence": "timetable_based",
                    "accessibility_status": _hub_accessible(origin_hub),
                    "disruption_warning": (
                        "Route may be affected by active verified disruption alert"
                        if route_disrupted
                        else None
                    ),
                    "last_service_warning": last_service_warning,
                    "night_safety_note": (
                        "Night travel advisory: verify departure at staffed station/terminal; no route is guaranteed safe."
                        if night_mode
                        else None
                    ),
                    "bookable": False,
                    "legs": legs,
                }
            )

        # Build scheduled service options if matched
        for svc in matching_services[:3]:
            if allowed and "bus" not in allowed:
                continue
            fare, fare_status = _estimate_fare_inr(total_straight_km * 1.18, "bus")
            ride_min = svc.duration_minutes or _estimate_transit_minutes(total_straight_km * 1.18, "bus")
            dep_str = svc.departure_time.strftime("%H:%M") if svc.departure_time else "Scheduled"
            is_late = bool(svc.departure_time and (svc.departure_time.hour >= 21 or svc.departure_time.hour < 5))
            options.append(
                {
                    "id": f"svc-{svc.id}",
                    "summary": f"{svc.bus_type.value.replace('_', ' ').title()} ({dep_str}) {svc.origin} → {svc.destination}",
                    "modes": ["bus"],
                    "total_duration_minutes": ride_min + 10,
                    "total_walking_meters": 450,
                    "transfers": 0,
                    "estimated_fare_inr": fare,
                    "fare_status": fare_status,
                    "fare_disclaimer": "Indicative KSRTC estimate; actual fare depends on bus class and stage rules.",
                    "data_confidence": "timetable_based",
                    "accessibility_status": "unknown",
                    "disruption_warning": (
                        "Corridor district has an active disruption alert"
                        if origin.get("district") in affected_districts or dest.get("district") in affected_districts
                        else None
                    ),
                    "last_service_warning": (
                        "Late-night scheduled service — verify return availability before boarding."
                        if (is_late or last_service_warning)
                        else None
                    ),
                    "bookable": False,
                    "legs": [
                        {
                            "step": 1,
                            "mode": "walk",
                            "instruction": f"Walk to {svc.origin} boarding stop",
                            "duration_minutes": 5,
                            "distance_meters": 250,
                            "fare_inr": 0.0,
                            "fare_status": "confirmed",
                            "data_status": "static_facility",
                        },
                        {
                            "step": 2,
                            "mode": "bus",
                            "instruction": f"Board {svc.service_name} ({dep_str}) via {svc.via_text or 'direct'}",
                            "duration_minutes": ride_min,
                            "distance_meters": int(total_straight_km * 1180),
                            "fare_inr": fare,
                            "fare_status": fare_status,
                            "data_status": "timetable_based",
                            "source": "KSRTC Schedule Dataset",
                        },
                        {
                            "step": 3,
                            "mode": "walk",
                            "instruction": f"Walk to {dest['label']}",
                            "duration_minutes": 5,
                            "distance_meters": 200,
                            "fare_inr": 0.0,
                            "fare_status": "confirmed",
                            "data_status": "static_facility",
                        },
                    ],
                }
            )

        # Build multimodal corridor suggestion if hubs exist near both endpoints (e.g., Metro/Rail/Ferry/Bus + First/Last mile)
        if origin_hubs and dest_hubs:
            o_hub, o_dist_m = origin_hubs[0]
            d_hub, d_dist_m = dest_hubs[0]
            hub_mode = o_hub.transport_category if o_hub.transport_category in ("metro", "railway", "ferry", "bus") else "bus"
            if (not allowed or hub_mode in allowed) and o_hub.id != d_hub.id:
                first_mile_mode = "auto" if o_dist_m > 800 else "walk"
                last_mile_mode = "auto" if d_dist_m > 800 else "walk"
                fm_min = _estimate_transit_minutes(o_dist_m / 1000.0, first_mile_mode) if first_mile_mode == "auto" else _estimate_walk_minutes(o_dist_m)
                lm_min = _estimate_transit_minutes(d_dist_m / 1000.0, last_mile_mode) if last_mile_mode == "auto" else _estimate_walk_minutes(d_dist_m)
                trunk_min = _estimate_transit_minutes(total_straight_km * 1.15, hub_mode)
                fm_fare, _ = _estimate_fare_inr(o_dist_m / 1000.0, first_mile_mode)
                trunk_fare, _ = _estimate_fare_inr(total_straight_km * 1.15, hub_mode)
                lm_fare, _ = _estimate_fare_inr(d_dist_m / 1000.0, last_mile_mode)
                total_fare = round((fm_fare or 0) + (trunk_fare or 0) + (lm_fare or 0), 0)

                if not (monsoon_mode and (first_mile_mode == "walk" and o_dist_m > 600)):
                    options.append(
                        {
                            "id": f"hub-chain-{o_hub.id}-{d_hub.id}",
                            "summary": f"{first_mile_mode.title()} → {hub_mode.title()} ({o_hub.name or 'Origin Hub'} to {d_hub.name or 'Dest Hub'})",
                            "modes": sorted({first_mile_mode, hub_mode, last_mile_mode}),
                            "total_duration_minutes": fm_min + trunk_min + lm_min + 6,
                            "total_walking_meters": (int(o_dist_m) if first_mile_mode == "walk" else 100)
                            + (int(d_dist_m) if last_mile_mode == "walk" else 100),
                            "transfers": 1 if (first_mile_mode != "walk" or last_mile_mode != "walk") else 0,
                            "estimated_fare_inr": total_fare,
                            "fare_status": "estimated",
                            "fare_disclaimer": "Estimated corridor fare; operator schedule/availability not guaranteed from OSM stop mapping alone.",
                            "data_confidence": "static_facility",
                            "accessibility_status": _hub_accessible(o_hub),
                            "disruption_warning": (
                                "Active verified disruption in origin/destination district"
                                if disruption_warnings
                                else None
                            ),
                            "last_service_warning": last_service_warning,
                            "bookable": False,
                            "legs": [
                                {
                                    "step": 1,
                                    "mode": first_mile_mode,
                                    "instruction": f"{'Take auto/taxi' if first_mile_mode == 'auto' else 'Walk'} {int(o_dist_m)} m to {o_hub.name or 'nearby transit stop'}",
                                    "duration_minutes": fm_min,
                                    "distance_meters": int(o_dist_m),
                                    "fare_inr": fm_fare,
                                    "fare_status": "confirmed" if first_mile_mode == "walk" else "estimated",
                                    "data_status": "static_facility",
                                },
                                {
                                    "step": 2,
                                    "mode": hub_mode,
                                    "instruction": f"Board {hub_mode} service from {o_hub.name or o_hub.facility_type} toward {d_hub.name or dest['label']}",
                                    "duration_minutes": trunk_min,
                                    "distance_meters": int(total_straight_km * 1150),
                                    "fare_inr": trunk_fare,
                                    "fare_status": "estimated",
                                    "data_status": "static_facility",
                                    "source": o_hub.source,
                                    "accessibility": _hub_accessible(o_hub),
                                },
                                {
                                    "step": 3,
                                    "mode": last_mile_mode,
                                    "instruction": f"{'Take auto/taxi' if last_mile_mode == 'auto' else 'Walk'} {int(d_dist_m)} m to {dest['label']}",
                                    "duration_minutes": lm_min,
                                    "distance_meters": int(d_dist_m),
                                    "fare_inr": lm_fare,
                                    "fare_status": "confirmed" if last_mile_mode == "walk" else "estimated",
                                    "data_status": "static_facility",
                                },
                            ],
                        }
                    )

        # FR-030: Never fabricate a route if no reliable public-transport route or hubs exist!
        if not options:
            auto_fare, _ = _estimate_fare_inr(total_straight_km, "auto")
            taxi_fare, _ = _estimate_fare_inr(total_straight_km, "taxi")
            return {
                "found": False,
                "origin": {k: v for k, v in origin.items() if k != "nearest_facility"},
                "destination": {k: v for k, v in dest.items() if k != "nearest_facility"},
                "message": (
                    "No verified public-transport route was found between these locations in PAATHA's current datasets. "
                    "Below are honest first/last-mile distance estimates without fabricated transit schedules."
                ),
                "options": [],
                "active_disruptions": disruption_warnings,
                "alternatives": [
                    {
                        "mode": "auto",
                        "label": "Autorickshaw estimate",
                        "distance_km": round(total_straight_km, 2),
                        "estimated_fare_inr": auto_fare,
                        "fare_status": "estimated",
                    },
                    {
                        "mode": "taxi",
                        "label": "Taxi / cab estimate",
                        "distance_km": round(total_straight_km, 2),
                        "estimated_fare_inr": taxi_fare,
                        "fare_status": "estimated",
                    },
                ],
            }

        # Rank options according to SRS Section 6.2
        if sort_by == "fastest":
            options.sort(key=lambda o: o["total_duration_minutes"])
        elif sort_by == "cheapest":
            options.sort(key=lambda o: (o["estimated_fare_inr"] if o["estimated_fare_inr"] is not None else 1e9))
        elif sort_by == "fewest_transfers":
            options.sort(key=lambda o: (o["transfers"], o["total_duration_minutes"]))
        elif sort_by == "accessible":
            options.sort(key=lambda o: (0 if o["accessibility_status"] == "step_free" else 1, o["total_walking_meters"]))
        else:
            # Recommended: balance duration, transfers, timetable confidence, and monsoon/walking impact
            def _score(opt: Dict[str, Any]) -> float:
                conf_bonus = -15.0 if opt["data_confidence"] == "timetable_based" else 0.0
                walk_weight = 0.025 if monsoon_mode else 0.01
                return (
                    opt["total_duration_minutes"]
                    + opt["transfers"] * 12.0
                    + opt["total_walking_meters"] * walk_weight
                    + conf_bonus
                )

            options.sort(key=_score)

        return {
            "found": True,
            "origin": {k: v for k, v in origin.items() if k != "nearest_facility"},
            "destination": {k: v for k, v in dest.items() if k != "nearest_facility"},
            "sort_by": sort_by,
            "monsoon_mode": monsoon_mode,
            "night_mode": night_mode,
            "accessible_only": accessible_only,
            "active_disruptions": disruption_warnings,
            "options": options,
        }
