"""PAATHA OpenStreetMap & Overpass API Transport Infrastructure Module."""

from .boundaries import KeralaBoundaryManager, boundary_manager, KERALA_DISTRICTS_META
from .client import (
    BaseOsmDataSource,
    OverpassApiClient,
    LocalExtractDataSource,
    OverpassClientError,
    OverpassRateLimitError,
    OverpassTimeoutError,
    build_osm_data_source,
)
from .queries import OverpassQueryManager, TRANSPORT_CATEGORIES
from .parser import OsmResponseParser, ParsedOsmElement
from .normalizer import OsmFacilityNormalizer, NormalizedFacility
from .validator import FacilityValidator, ValidationResult
from .deduplicator import FacilityDeduplicator, DuplicateMatch
from .pipeline import OsmIngestionPipeline, run_scheduled_kerala_sync
from .exporter import FacilityExporter

__all__ = [
    "KeralaBoundaryManager",
    "boundary_manager",
    "KERALA_DISTRICTS_META",
    "BaseOsmDataSource",
    "OverpassApiClient",
    "LocalExtractDataSource",
    "OverpassClientError",
    "OverpassRateLimitError",
    "OverpassTimeoutError",
    "build_osm_data_source",
    "OverpassQueryManager",
    "TRANSPORT_CATEGORIES",
    "OsmResponseParser",
    "ParsedOsmElement",
    "OsmFacilityNormalizer",
    "NormalizedFacility",
    "FacilityValidator",
    "ValidationResult",
    "FacilityDeduplicator",
    "DuplicateMatch",
    "OsmIngestionPipeline",
    "run_scheduled_kerala_sync",
    "FacilityExporter",
]
