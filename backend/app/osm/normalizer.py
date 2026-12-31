"""
Normalizes raw OSM elements and tags into canonical PAATHA transport infrastructure records.
Preserves Malayalam (`name:ml`) and local-language tags without stripping Unicode characters.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from .boundaries import boundary_manager
from .parser import ParsedOsmElement


def clean_text(value: Optional[Any]) -> Optional[str]:
    if value is None:
        return None
    text = unicodedata.normalize("NFC", str(value))
    text = re.sub(r"\s+", " ", text).strip()
    return text if text else None


def normalize_name_for_search(name: Optional[str]) -> Optional[str]:
    cleaned = clean_text(name)
    if not cleaned:
        return None
    # Collapse common punctuation for fuzzy/search matching while preserving alphanumeric + Malayalam
    normalized = re.sub(r"[^\w\s\u0D00-\u0D7F]", " ", cleaned.lower())
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized or None


def _is_truthy_tag(tags: Dict[str, Any], key: str) -> bool:
    return str(tags.get(key, "")).strip().lower() in {"yes", "true", "1", "designated"}


def classify_osm_tags(
    tags: Dict[str, Any], hint_category: Optional[str] = None
) -> Tuple[str, str]:
    """
    Classify raw OSM tags into (transport_category, facility_type).
    Handles missing or ambiguous tags gracefully without throwing.
    """
    t = {str(k).lower(): str(v).strip().lower() for k, v in tags.items() if v is not None}

    # 1. Airport & Aerodrome
    if t.get("aeroway") == "aerodrome":
        return "airport", "aerodrome"
    if t.get("aeroway") == "terminal":
        return "airport", "airport_terminal"

    # 2. Metro & Urban Rail
    if t.get("railway") == "subway_entrance":
        return "metro", "subway_entrance"
    if t.get("station") == "subway" or t.get("subway") == "yes":
        return "metro", "metro_station"
    if t.get("railway") == "station" and (
        "metro" in t.get("network", "") or "kmrl" in t.get("operator", "")
    ):
        return "metro", "metro_station"

    # 3. Ferry & Water Transport
    if t.get("amenity") == "ferry_terminal":
        name_l = t.get("name", "")
        ftype = "boat_jetty" if "jetty" in name_l else "ferry_terminal"
        return "ferry", ftype
    if t.get("route") == "ferry":
        return "ferry", "ferry_route"
    if t.get("ferry") == "yes" and t.get("public_transport") in {"station", "platform", "stop_position"}:
        return "ferry", "ferry_terminal" if t.get("public_transport") == "station" else "boat_jetty"

    # 4. Railway Infrastructure
    if t.get("railway") == "station":
        return "railway", "railway_station"
    if t.get("railway") == "halt":
        return "railway", "railway_halt"
    if t.get("railway") == "tram_stop":
        return "railway", "tram_stop"
    if t.get("railway") == "platform":
        return "railway", "railway_platform"
    if t.get("train") == "yes" and t.get("public_transport") in {"station", "platform", "stop_position"}:
        return "railway", "railway_station"

    # 5. Bus Infrastructure
    if t.get("amenity") == "bus_station":
        return "bus", "bus_station"
    if t.get("highway") == "bus_stop":
        return "bus", "bus_stop"
    if t.get("public_transport") == "station" and (
        t.get("bus") == "yes" or "bus" in t.get("network", "") or hint_category == "bus"
    ):
        return "bus", "bus_station"
    if t.get("public_transport") == "platform":
        return "bus" if (t.get("bus") == "yes" or hint_category in (None, "bus")) else hint_category, "platform"
    if t.get("public_transport") == "stop_position":
        return "bus" if (t.get("bus") == "yes" or hint_category in (None, "bus")) else hint_category, "stop_position"
    if t.get("public_transport") == "station":
        return hint_category or "other", "public_transport_station"

    # 6. Taxi & Autorickshaw
    if t.get("amenity") in {"taxi", "rickshaw"}:
        return "taxi", "taxi_stand" if t.get("amenity") == "taxi" else "autorickshaw_stand"

    # 7. Parking & Stop Area Interchange
    if t.get("public_transport") == "stop_area":
        return "parking_interchange", "stop_area"
    if t.get("amenity") == "parking":
        return "parking_interchange", "park_and_ride" if t.get("park_ride") == "yes" else "parking"

    if hint_category:
        return hint_category, "unclassified_facility"
    return "other", "unknown"


def extract_address(tags: Dict[str, Any]) -> Optional[str]:
    full = clean_text(tags.get("addr:full"))
    if full:
        return full
    parts = [
        clean_text(tags.get("addr:housename")),
        clean_text(tags.get("addr:street")),
        clean_text(tags.get("addr:place") or tags.get("addr:suburb") or tags.get("addr:village")),
        clean_text(tags.get("addr:city") or tags.get("addr:town")),
        clean_text(tags.get("addr:district")),
        clean_text(tags.get("addr:postcode")),
    ]
    non_empty = [p for p in parts if p]
    return ", ".join(non_empty) if non_empty else None


def extract_accessibility(tags: Dict[str, Any]) -> Dict[str, Any]:
    """Extract documented accessibility attributes without inferring missing values (BR-013)."""
    wheelchair = clean_text(tags.get("wheelchair"))
    tactile = clean_text(tags.get("tactile_paving"))
    shelter = clean_text(tags.get("shelter"))
    bench = clean_text(tags.get("bench"))
    lit = clean_text(tags.get("lit"))
    step_free = (
        True if wheelchair == "yes" else (False if wheelchair == "no" else None)
    )
    return {
        "wheelchair": wheelchair or "unknown",
        "tactile_paving": tactile or "unknown",
        "shelter": shelter or "unknown",
        "bench": bench or "unknown",
        "lit": lit or "unknown",
        "step_free": step_free,
    }


@dataclass
class NormalizedFacility:
    osm_type: str
    osm_id: int
    name: Optional[str]
    name_normalized: Optional[str]
    local_name: Optional[str]
    alt_name: Optional[str]
    transport_category: str
    facility_type: str
    latitude: Optional[float]
    longitude: Optional[float]
    geom_geojson: Optional[Dict[str, Any]]
    address: Optional[str]
    district: Optional[str]
    city: Optional[str]
    operator: Optional[str]
    network: Optional[str]
    accessibility_info: Dict[str, Any]
    osm_tags: Dict[str, Any]
    osm_version: Optional[int]
    osm_changeset: Optional[int]
    last_osm_update_timestamp: Optional[datetime]
    members: List[Dict[str, Any]] = field(default_factory=list)
    stop_code: Optional[str] = None
    source: str = "OpenStreetMap (Overpass API)"


class OsmFacilityNormalizer:
    """Transforms ParsedOsmElement objects into NormalizedFacility records."""

    def normalize(self, elem: ParsedOsmElement) -> NormalizedFacility:
        tags = elem.tags or {}
        name = clean_text(
            tags.get("name:en")
            or tags.get("name")
            or tags.get("official_name")
            or tags.get("short_name")
        )
        # Preserve raw Malayalam name:ml; fallback to `name` if `name` is Malayalam script and `name:ml` missing
        local_name = clean_text(tags.get("name:ml"))
        if not local_name:
            raw_name = clean_text(tags.get("name"))
            if raw_name and any("\u0d00" <= ch <= "\u0d7f" for ch in raw_name):
                local_name = raw_name

        alt_name = clean_text(
            tags.get("alt_name")
            or tags.get("loc_name")
            or tags.get("old_name")
            or tags.get("short_name")
        )
        if alt_name == name:
            alt_name = clean_text(tags.get("loc_name"))

        transport_category, facility_type = classify_osm_tags(tags, elem.hint_category)

        raw_district = clean_text(tags.get("addr:district") or tags.get("is_in:district"))
        district = boundary_manager.normalize_district_name(raw_district) if raw_district else None

        city = clean_text(
            tags.get("addr:city")
            or tags.get("addr:town")
            or tags.get("is_in:city")
            or tags.get("addr:village")
            or tags.get("addr:suburb")
        )
        operator = clean_text(tags.get("operator"))
        network = clean_text(tags.get("network"))
        stop_code = clean_text(tags.get("ref") or tags.get("gtfs:stop_id") or tags.get("uic_ref"))

        return NormalizedFacility(
            osm_type=elem.osm_type,
            osm_id=elem.osm_id,
            name=name,
            name_normalized=normalize_name_for_search(name or local_name or alt_name),
            local_name=local_name,
            alt_name=alt_name,
            transport_category=transport_category,
            facility_type=facility_type,
            latitude=elem.latitude,
            longitude=elem.longitude,
            geom_geojson=elem.geom_geojson,
            address=extract_address(tags),
            district=district,
            city=city,
            operator=operator,
            network=network,
            accessibility_info=extract_accessibility(tags),
            osm_tags=tags,
            osm_version=elem.osm_version,
            osm_changeset=elem.osm_changeset,
            last_osm_update_timestamp=elem.osm_timestamp,
            members=elem.members,
            stop_code=stop_code,
        )
