"""
Parses raw Overpass API JSON responses (nodes, ways, relations) into structured elements.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


@dataclass
class ParsedOsmElement:
    osm_type: str  # node | way | relation
    osm_id: int
    latitude: Optional[float]
    longitude: Optional[float]
    geom_geojson: Optional[Dict[str, Any]]
    tags: Dict[str, Any] = field(default_factory=dict)
    members: List[Dict[str, Any]] = field(default_factory=list)
    osm_timestamp: Optional[datetime] = None
    osm_version: Optional[int] = None
    osm_changeset: Optional[int] = None
    hint_category: Optional[str] = None


def _parse_iso_timestamp(raw_ts: Optional[str]) -> Optional[datetime]:
    if not raw_ts:
        return None
    try:
        cleaned = raw_ts.strip().replace("Z", "+00:00")
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None


def _extract_coordinates_and_geom(
    elem: Dict[str, Any]
) -> Tuple[Optional[float], Optional[float], Optional[Dict[str, Any]]]:
    etype = elem.get("type")

    # 1. Node: direct lat/lon
    if etype == "node":
        lat = elem.get("lat")
        lon = elem.get("lon")
        if lat is not None and lon is not None:
            geom = {"type": "Point", "coordinates": [float(lon), float(lat)]}
            return float(lat), float(lon), geom
        return None, None, None

    # 2. Way or Relation: prefer Overpass `center`, then `geometry`, then `bounds`
    lat: Optional[float] = None
    lon: Optional[float] = None
    geom_geojson: Optional[Dict[str, Any]] = None

    center = elem.get("center")
    if isinstance(center, dict) and center.get("lat") is not None and center.get("lon") is not None:
        lat = float(center["lat"])
        lon = float(center["lon"])
        geom_geojson = {"type": "Point", "coordinates": [lon, lat]}

    geometry = elem.get("geometry")
    if isinstance(geometry, list) and geometry:
        coords = [
            [float(pt["lon"]), float(pt["lat"])]
            for pt in geometry
            if isinstance(pt, dict) and pt.get("lat") is not None and pt.get("lon") is not None
        ]
        if coords:
            if lat is None or lon is None:
                lon = sum(c[0] for c in coords) / len(coords)
                lat = sum(c[1] for c in coords) / len(coords)
            if len(coords) >= 4 and coords[0] == coords[-1]:
                geom_geojson = {"type": "Polygon", "coordinates": [coords]}
            elif len(coords) >= 2:
                geom_geojson = {"type": "LineString", "coordinates": coords}

    bounds = elem.get("bounds")
    if (lat is None or lon is None) and isinstance(bounds, dict):
        minlat = bounds.get("minlat")
        maxlat = bounds.get("maxlat")
        minlon = bounds.get("minlon")
        maxlon = bounds.get("maxlon")
        if None not in (minlat, maxlat, minlon, maxlon):
            lat = (float(minlat) + float(maxlat)) / 2.0
            lon = (float(minlon) + float(maxlon)) / 2.0
            geom_geojson = {"type": "Point", "coordinates": [lon, lat]}

    # Relation member geometry fallback (if relation returned members with lat/lon or member geometry)
    if (lat is None or lon is None) and etype == "relation":
        pts: List[Tuple[float, float]] = []
        for member in elem.get("members", []):
            if not isinstance(member, dict):
                continue
            if member.get("lat") is not None and member.get("lon") is not None:
                pts.append((float(member["lat"]), float(member["lon"])))
            elif isinstance(member.get("geometry"), list):
                for pt in member["geometry"]:
                    if isinstance(pt, dict) and pt.get("lat") is not None and pt.get("lon") is not None:
                        pts.append((float(pt["lat"]), float(pt["lon"])))
        if pts:
            lat = sum(p[0] for p in pts) / len(pts)
            lon = sum(p[1] for p in pts) / len(pts)
            geom_geojson = {"type": "Point", "coordinates": [lon, lat]}

    return lat, lon, geom_geojson


class OsmResponseParser:
    """Converts Overpass JSON elements into ParsedOsmElement objects."""

    VALID_TYPES = {"node", "way", "relation"}

    def parse_response(
        self, payload: Dict[str, Any], *, hint_category: Optional[str] = None
    ) -> List[ParsedOsmElement]:
        elements = payload.get("elements", [])
        if not isinstance(elements, list):
            return []

        parsed: List[ParsedOsmElement] = []
        for raw in elements:
            if not isinstance(raw, dict):
                continue
            etype = str(raw.get("type", "")).lower()
            raw_id = raw.get("id")
            if etype not in self.VALID_TYPES or raw_id is None:
                continue
            try:
                osm_id = int(raw_id)
            except (TypeError, ValueError):
                continue

            tags = raw.get("tags") or {}
            if not isinstance(tags, dict):
                tags = {}

            lat, lon, geom_geojson = _extract_coordinates_and_geom(raw)
            members = raw.get("members") if isinstance(raw.get("members"), list) else []

            parsed.append(
                ParsedOsmElement(
                    osm_type=etype,
                    osm_id=osm_id,
                    latitude=lat,
                    longitude=lon,
                    geom_geojson=geom_geojson,
                    tags=dict(tags),
                    members=members,
                    osm_timestamp=_parse_iso_timestamp(raw.get("timestamp")),
                    osm_version=int(raw["version"]) if raw.get("version") is not None else None,
                    osm_changeset=int(raw["changeset"]) if raw.get("changeset") is not None else None,
                    hint_category=hint_category,
                )
            )
        return parsed
