"""
Overpass QL Query Management for Kerala transport infrastructure categories.
Uses separate, bounded queries per transport mode to prevent public Overpass timeouts.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .boundaries import KERALA_STATE_ISO, boundary_manager

QUERIES_DIR = Path(__file__).resolve().parent / "queries"


@dataclass(frozen=True)
class CategoryQueryConfig:
    category: str
    label: str
    label_ml: str
    ql_filename: str
    description: str
    osm_tags_summary: Tuple[str, ...]


TRANSPORT_CATEGORIES: Dict[str, CategoryQueryConfig] = {
    "bus": CategoryQueryConfig(
        category="bus",
        label="Bus Infrastructure",
        label_ml="ബസ് സൗകര്യങ്ങൾ",
        ql_filename="bus.ql",
        description="Bus stops, bus stations/stands, public transport platforms and stop positions",
        osm_tags_summary=(
            "highway=bus_stop",
            "amenity=bus_station",
            "public_transport=platform",
            "public_transport=stop_position",
            "public_transport=station",
        ),
    ),
    "railway": CategoryQueryConfig(
        category="railway",
        label="Railway Infrastructure",
        label_ml="റെയിൽവേ സ്റ്റേഷനുകൾ",
        ql_filename="railway.ql",
        description="Indian Railways stations, halts, tram stops and railway platforms",
        osm_tags_summary=(
            "railway=station",
            "railway=halt",
            "railway=tram_stop",
            "railway=platform",
            "public_transport=station[train=yes]",
        ),
    ),
    "metro": CategoryQueryConfig(
        category="metro",
        label="Metro & Urban Rail",
        label_ml="മെട്രോ റെയിൽ",
        ql_filename="metro.ql",
        description="Metro stations, subway entrances, and urban rail stations (e.g., KMRL)",
        osm_tags_summary=(
            "railway=subway_entrance",
            "railway=station[station=subway]",
            "station=subway",
            "public_transport=station[subway=yes]",
        ),
    ),
    "ferry": CategoryQueryConfig(
        category="ferry",
        label="Ferry & Water Transport",
        label_ml="ബോട്ട് ജെട്ടികളും ഫെറിയും",
        ql_filename="ferry.ql",
        description="Ferry terminals, boat jetties, Kochi Water Metro & SWTD stations",
        osm_tags_summary=(
            "amenity=ferry_terminal",
            "public_transport=station[ferry=yes]",
            "public_transport=platform[ferry=yes]",
            "route=ferry",
        ),
    ),
    "airport": CategoryQueryConfig(
        category="airport",
        label="Airports & Aerodromes",
        label_ml="വിമാനത്താവളങ്ങൾ",
        ql_filename="airport.ql",
        description="Aerodromes, international/domestic airports and passenger terminals",
        osm_tags_summary=("aeroway=aerodrome", "aeroway=terminal"),
    ),
    "taxi": CategoryQueryConfig(
        category="taxi",
        label="Taxi & Autorickshaw Stands",
        label_ml="ടാക്സി / ഓട്ടോ സ്റ്റാൻഡുകൾ",
        ql_filename="taxi.ql",
        description="Taxi stands and autorickshaw pickup stands",
        osm_tags_summary=("amenity=taxi", "amenity=rickshaw"),
    ),
    "parking_interchange": CategoryQueryConfig(
        category="parking_interchange",
        label="Parking & Multimodal Interchanges",
        label_ml="പാർക്കിംഗ് & ഇന്റർചേഞ്ചുകൾ",
        ql_filename="parking_interchange.ql",
        description="Park-and-ride parking facilities and public_transport=stop_area interchange hubs",
        osm_tags_summary=("amenity=parking", "public_transport=stop_area"),
    ),
}


def _escape_overpass_literal(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').strip()


class OverpassQueryManager:
    """Renders modular, configurable Overpass QL queries per category and geographic scope."""

    def __init__(self, queries_dir: Optional[Path] = None):
        self.queries_dir = queries_dir or QUERIES_DIR

    def list_categories(self) -> List[Dict]:
        return [
            {
                "category": cfg.category,
                "label": cfg.label,
                "label_ml": cfg.label_ml,
                "description": cfg.description,
                "osm_tags": list(cfg.osm_tags_summary),
            }
            for cfg in TRANSPORT_CATEGORIES.values()
        ]

    def load_template(self, category: str) -> str:
        cfg = TRANSPORT_CATEGORIES.get(category)
        if not cfg:
            raise ValueError(f"Unsupported transport category '{category}'. Valid: {list(TRANSPORT_CATEGORIES)}")
        ql_path = self.queries_dir / cfg.ql_filename
        if not ql_path.exists():
            raise FileNotFoundError(f"Overpass QL template missing: {ql_path}")
        return ql_path.read_text(encoding="utf-8")

    def build_query(
        self,
        category: str,
        *,
        scope: str = "kerala",
        district: Optional[str] = None,
        city: Optional[str] = None,
        bbox: Optional[Tuple[float, float, float, float]] = None,
        timeout_seconds: int = 45,
    ) -> str:
        """
        Render an Overpass QL query for one transport category and geographic scope.

        scope:
          - 'kerala': entire Kerala state administrative boundary (ISO3166-2=IN-KL)
          - 'district': specific Kerala district via verified OSM relation area ID
          - 'city': specific city/town administrative boundary inside Kerala
          - 'bbox': custom [south, west, north, east] bounding box
        """
        template = self.load_template(category)

        if scope == "bbox":
            if not bbox or len(bbox) != 4:
                raise ValueError("bbox scope requires (south, west, north, east)")
            south, west, north, east = bbox
            area_init = "// Scope: custom geographic bounding box"
            spatial_filter = f"({south:.6f},{west:.6f},{north:.6f},{east:.6f})"
        elif scope == "district":
            if not district:
                raise ValueError("district scope requires a Kerala district name or code")
            meta = boundary_manager.get_district_meta(district)
            if not meta:
                raise ValueError(f"Unknown Kerala district '{district}'")
            area_init = (
                f"// Scope: {meta.name} District (OSM Relation {meta.osm_relation_id})\n"
                f"area({meta.overpass_area_id})->.target;"
            )
            spatial_filter = "(area.target)"
        elif scope == "city":
            if not city or not city.strip():
                raise ValueError("city scope requires a non-empty city name")
            escaped_city = _escape_overpass_literal(city)
            area_init = (
                f'// Scope: City/Municipality "{escaped_city}" within Kerala\n'
                f'area["ISO3166-2"="{KERALA_STATE_ISO}"]["boundary"="administrative"]["admin_level"="4"]->.kerala;\n'
                f'area["name"~"{escaped_city}",i]["boundary"="administrative"](area.kerala)->.target;'
            )
            spatial_filter = "(area.target)"
        elif scope == "kerala":
            area_init = (
                f'// Scope: Kerala State (ISO3166-2={KERALA_STATE_ISO})\n'
                f'area["ISO3166-2"="{KERALA_STATE_ISO}"]["boundary"="administrative"]["admin_level"="4"]->.target;'
            )
            spatial_filter = "(area.target)"
        else:
            raise ValueError(f"Unsupported scope '{scope}'. Expected kerala | district | city | bbox")

        rendered = (
            template.replace("{{TIMEOUT}}", str(int(timeout_seconds)))
            .replace("{{AREA_INIT}}", area_init)
            .replace("{{FILTER}}", spatial_filter)
        )
        return rendered.strip() + "\n"
