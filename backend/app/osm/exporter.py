"""
Exports cleaned PAATHA transport infrastructure datasets to GeoJSON, CSV, and JSON
with OpenStreetMap ODbL attribution and export timestamps.
"""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional


class FacilityExporter:
    """Formats TransportFacility collections into GeoJSON, CSV, or JSON payloads."""

    OSM_ATTRIBUTION = "© OpenStreetMap contributors (ODbL)"

    @staticmethod
    def _serialize_facility(f: Any) -> Dict[str, Any]:
        return {
            "id": str(f.id),
            "osm_type": f.osm_type,
            "osm_id": f.osm_id,
            "name": f.name,
            "local_name": f.local_name,
            "alt_name": f.alt_name,
            "transport_category": f.transport_category,
            "facility_type": f.facility_type,
            "latitude": f.latitude,
            "longitude": f.longitude,
            "address": f.address,
            "district": f.district,
            "city": f.city,
            "operator": f.operator,
            "network": f.network,
            "accessibility_info": f.accessibility_info or {},
            "source": f.source,
            "source_attribution": f.source_attribution,
            "verification_status": f.verification_status,
            "data_quality_status": f.data_quality_status,
            "data_quality_score": f.data_quality_score,
            "is_within_kerala": f.is_within_kerala,
            "last_osm_update_timestamp": (
                f.last_osm_update_timestamp.isoformat() if f.last_osm_update_timestamp else None
            ),
            "last_imported_timestamp": (
                f.last_imported_timestamp.isoformat() if f.last_imported_timestamp else None
            ),
            "osm_tags": f.osm_tags or {},
        }

    def to_geojson(
        self,
        facilities: Iterable[Any],
        *,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        now_iso = datetime.now(timezone.utc).isoformat()
        features: List[Dict[str, Any]] = []
        for f in facilities:
            props = self._serialize_facility(f)
            geom = f.geom_geojson or {
                "type": "Point",
                "coordinates": [float(f.longitude), float(f.latitude)],
            }
            features.append(
                {
                    "type": "Feature",
                    "id": f"{f.osm_type}/{f.osm_id}",
                    "geometry": geom,
                    "properties": props,
                }
            )
        return {
            "type": "FeatureCollection",
            "metadata": {
                "platform": "PAATHA — Kerala Unified Smart Transport Platform",
                "attribution": self.OSM_ATTRIBUTION,
                "license": "Open Database License (ODbL) 1.0",
                "exported_at": now_iso,
                "count": len(features),
                "filters": filters or {},
                "disclaimer": (
                    "OpenStreetMap is community-contributed data. Presence of a mapped facility "
                    "does not guarantee live vehicle service or confirmed timetables."
                ),
            },
            "features": features,
        }

    def to_json(
        self,
        facilities: Iterable[Any],
        *,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        items = [self._serialize_facility(f) for f in facilities]
        return {
            "metadata": {
                "platform": "PAATHA",
                "attribution": self.OSM_ATTRIBUTION,
                "license": "ODbL 1.0",
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "count": len(items),
                "filters": filters or {},
            },
            "facilities": items,
        }

    def to_csv(self, facilities: Iterable[Any]) -> str:
        output = io.StringIO()
        fieldnames = [
            "id",
            "osm_type",
            "osm_id",
            "name",
            "local_name",
            "alt_name",
            "transport_category",
            "facility_type",
            "latitude",
            "longitude",
            "district",
            "city",
            "address",
            "operator",
            "network",
            "verification_status",
            "data_quality_status",
            "data_quality_score",
            "source",
            "source_attribution",
            "last_osm_update_timestamp",
            "last_imported_timestamp",
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        for f in facilities:
            row = self._serialize_facility(f)
            writer.writerow({k: row.get(k) for k in fieldnames})
        return output.getvalue()
