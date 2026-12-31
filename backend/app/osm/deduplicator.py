"""
Duplicate detection for transport infrastructure:
1. Primary identity key: composite (osm_type, osm_id) — never merges distinct OSM element types.
2. Secondary geographical duplicate detection: identifies nearby facilities of the same category
   with matching or empty names within a tight threshold and flags them for review rather than
   blindly merging them.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Iterable, Optional, Tuple
import uuid

from .normalizer import NormalizedFacility


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    earth_r_m = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    return 2.0 * earth_r_m * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))


def name_similarity(a: Optional[str], b: Optional[str]) -> float:
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a.lower().strip(), b.lower().strip()).ratio()


@dataclass
class DuplicateMatch:
    candidate_id: uuid.UUID
    distance_meters: float
    similarity_score: float
    reason: str


class FacilityDeduplicator:
    """
    Detects exact source duplicates via (osm_type, osm_id) and flags potential
    geographical duplicates for administrative review.
    """

    def __init__(self, proximity_threshold_meters: float = 35.0, min_name_similarity: float = 0.78):
        self.proximity_threshold_meters = proximity_threshold_meters
        self.min_name_similarity = min_name_similarity

    @staticmethod
    def source_key(osm_type: str, osm_id: int) -> Tuple[str, int]:
        return (osm_type.lower(), int(osm_id))

    def find_possible_geographical_duplicate(
        self,
        incoming: NormalizedFacility,
        candidates: Iterable[object],
    ) -> Optional[DuplicateMatch]:
        """
        Inspect nearby DB facilities (pre-filtered by bounding box) to see if `incoming`
        is likely a duplicate representation (e.g., bus_stop node + platform way for the same stop).
        Returns the strongest match so it can be flagged for review without blind merging.
        """
        if incoming.latitude is None or incoming.longitude is None:
            return None

        best: Optional[DuplicateMatch] = None
        for existing in candidates:
            # Skip identical OSM source record (handled by exact upsert)
            if (
                getattr(existing, "osm_type", None) == incoming.osm_type
                and getattr(existing, "osm_id", None) == incoming.osm_id
            ):
                continue

            # Only compare facilities in the same transport category
            if getattr(existing, "transport_category", None) != incoming.transport_category:
                continue

            ex_lat = getattr(existing, "latitude", None)
            ex_lon = getattr(existing, "longitude", None)
            if ex_lat is None or ex_lon is None:
                continue

            dist_m = haversine_meters(incoming.latitude, incoming.longitude, ex_lat, ex_lon)
            if dist_m > self.proximity_threshold_meters:
                continue

            in_name = incoming.name_normalized or incoming.name
            ex_name = getattr(existing, "name_normalized", None) or getattr(existing, "name", None)

            if in_name and ex_name:
                sim = name_similarity(in_name, ex_name)
                if sim >= self.min_name_similarity:
                    reason = (
                        f"Same category ({incoming.transport_category}), "
                        f"{dist_m:.1f}m apart, name similarity {sim:.2f}"
                    )
                    if best is None or dist_m < best.distance_meters:
                        best = DuplicateMatch(
                            candidate_id=existing.id,
                            distance_meters=round(dist_m, 2),
                            similarity_score=round(sim, 3),
                            reason=reason,
                        )
            elif dist_m <= 12.0 and getattr(existing, "facility_type", None) == incoming.facility_type:
                # Very close unnamed duplicate of identical facility_type
                reason = f"Unnamed {incoming.facility_type} within {dist_m:.1f}m"
                if best is None or dist_m < best.distance_meters:
                    best = DuplicateMatch(
                        candidate_id=existing.id,
                        distance_meters=round(dist_m, 2),
                        similarity_score=0.0,
                        reason=reason,
                    )

        return best
