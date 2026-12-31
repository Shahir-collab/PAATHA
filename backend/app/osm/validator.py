"""
Validates normalized OSM facilities for coordinate integrity, Kerala boundary containment,
completeness, and honest quality classification.
Never deletes records merely for missing names, and never marks OSM imports as officially verified.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional

from .boundaries import boundary_manager
from .normalizer import NormalizedFacility


@dataclass
class ValidationResult:
    is_valid: bool
    is_within_kerala: bool
    resolved_district: Optional[str]
    data_quality_score: float
    data_quality_status: str  # excellent | good | fair | incomplete | invalid
    verification_status: str  # always 'osm_imported' on ingestion
    issues: List[str] = field(default_factory=list)
    rejection_reason: Optional[str] = None


def is_valid_coordinate(lat: Optional[float], lon: Optional[float]) -> bool:
    if lat is None or lon is None:
        return False
    if math.isnan(lat) or math.isnan(lon) or math.isinf(lat) or math.isinf(lon):
        return False
    if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
        return False
    if abs(lat) < 1e-6 and abs(lon) < 1e-6:
        return False
    return True


class FacilityValidator:
    """Validates normalized transport facilities against Kerala boundary and data-quality rules."""

    def validate(
        self,
        facility: NormalizedFacility,
        *,
        enforce_kerala_boundary: bool = True,
    ) -> ValidationResult:
        issues: List[str] = []

        # 1. Coordinate sanity check
        if not is_valid_coordinate(facility.latitude, facility.longitude):
            return ValidationResult(
                is_valid=False,
                is_within_kerala=False,
                resolved_district=None,
                data_quality_score=0.0,
                data_quality_status="invalid",
                verification_status="osm_imported",
                issues=["invalid_coordinates"],
                rejection_reason="Missing or out-of-range latitude/longitude",
            )

        lat = float(facility.latitude)
        lon = float(facility.longitude)

        # 2. Kerala boundary polygon check
        within_kerala = boundary_manager.is_point_in_kerala(lat, lon)
        if enforce_kerala_boundary and not within_kerala:
            return ValidationResult(
                is_valid=False,
                is_within_kerala=False,
                resolved_district=None,
                data_quality_score=0.0,
                data_quality_status="invalid",
                verification_status="osm_imported",
                issues=["outside_kerala_boundary"],
                rejection_reason=f"Coordinate ({lat:.5f}, {lon:.5f}) falls outside Kerala administrative boundary",
            )

        # 3. Resolve district authoritatively via polygon containment, fallback to normalized tag
        poly_district = boundary_manager.resolve_district(lat, lon) if within_kerala else None
        resolved_district = poly_district or facility.district
        if not resolved_district:
            issues.append("missing_district")

        # 4. Completeness checks (preserve unnamed or sparse facilities instead of deleting!)
        score = 0.25  # Base score for valid geometry inside Kerala + preserved OSM ID

        if facility.name or facility.local_name:
            score += 0.25
        else:
            issues.append("missing_name")

        if facility.local_name:
            score += 0.10
        else:
            issues.append("missing_local_name")

        if facility.transport_category != "other" and facility.facility_type != "unknown":
            score += 0.15
        else:
            issues.append("missing_transport_category")

        if facility.operator or facility.network:
            score += 0.10
        else:
            issues.append("missing_operator_or_network")

        if resolved_district:
            score += 0.05

        if facility.city or facility.address:
            score += 0.05

        acc = facility.accessibility_info or {}
        if any(acc.get(k) not in (None, "unknown") for k in ("wheelchair", "shelter", "tactile_paving")):
            score += 0.05

        score = round(min(1.0, score), 3)

        if score >= 0.85 and "missing_name" not in issues:
            quality_status = "excellent"
        elif score >= 0.65 and "missing_name" not in issues:
            quality_status = "good"
        elif score >= 0.45 and "missing_name" not in issues:
            quality_status = "fair"
        else:
            quality_status = "incomplete"

        return ValidationResult(
            is_valid=True,
            is_within_kerala=within_kerala,
            resolved_district=resolved_district,
            data_quality_score=score,
            data_quality_status=quality_status,
            verification_status="osm_imported",
            issues=issues,
        )
