"""
Automated tests for PAATHA OpenStreetMap & Overpass Transport Infrastructure Pipeline.
All Overpass HTTP interactions use mocked httpx transports (no live network dependency).
"""

import json
import httpx
import pytest

from app.osm.boundaries import boundary_manager
from app.osm.client import (
    OverpassApiClient,
    OverpassClientError,
    OverpassRateLimitError,
    OverpassTimeoutError,
)
from app.osm.deduplicator import FacilityDeduplicator
from app.osm.exporter import FacilityExporter
from app.osm.normalizer import OsmFacilityNormalizer
from app.osm.parser import OsmResponseParser
from app.osm.pipeline import OsmIngestionPipeline
from app.osm.queries import OverpassQueryManager
from app.osm.validator import FacilityValidator
from app.services.spatial import find_nearby_facilities


SAMPLE_OVERPASS_PAYLOAD = {
    "version": 0.6,
    "elements": [
        # 1. Valid node with Malayalam name and tags (Ernakulam)
        {
            "type": "node",
            "id": 1001,
            "lat": 9.9675,
            "lon": 76.3189,
            "timestamp": "2026-08-10T10:15:00Z",
            "version": 4,
            "changeset": 998877,
            "tags": {
                "highway": "bus_stop",
                "name": "Vyttila Mobility Hub",
                "name:ml": "വൈറ്റില മൊബിലിറ്റി ഹബ്ബ്",
                "operator": "KSRTC",
                "network": "Kochi City Bus",
                "wheelchair": "yes",
                "shelter": "yes",
                "addr:city": "Kochi",
            },
        },
        # 2. Way with same numeric ID (1001) -> must NOT collide with node 1001!
        {
            "type": "way",
            "id": 1001,
            "center": {"lat": 9.9688, "lon": 76.3182},
            "tags": {
                "railway": "station",
                "station": "subway",
                "name": "Vyttila Metro Station",
                "name:ml": "വൈറ്റില മെട്രോ സ്റ്റേഷൻ",
                "operator": "KMRL",
            },
        },
        # 3. Unnamed bus stop -> must NOT be deleted; should be flagged 'incomplete'
        {
            "type": "node",
            "id": 1002,
            "lat": 10.0159,
            "lon": 76.3419,
            "tags": {"highway": "bus_stop"},
        },
        # 4. Missing tags altogether -> handled gracefully as unclassified/incomplete
        {
            "type": "node",
            "id": 1003,
            "lat": 10.1099,
            "lon": 76.3495,
            "tags": {},
        },
        # 5. Near-duplicate bus stop ~10m from Vyttila Hub -> flagged for review, not blindly merged
        {
            "type": "node",
            "id": 1004,
            "lat": 9.96755,
            "lon": 76.31895,
            "tags": {
                "public_transport": "platform",
                "bus": "yes",
                "name": "Vyttila Mobility Hub",
            },
        },
        # 6. Relation stop_area linking node 1001 & way 1001
        {
            "type": "relation",
            "id": 5001,
            "center": {"lat": 9.9680, "lon": 76.3185},
            "tags": {"public_transport": "stop_area", "name": "Vyttila Interchange"},
            "members": [
                {"type": "node", "ref": 1001, "role": "platform"},
                {"type": "way", "ref": 1001, "role": "station"},
            ],
        },
        # 7. Invalid coordinate (0, 0) -> rejected
        {
            "type": "node",
            "id": 1005,
            "lat": 0.0,
            "lon": 0.0,
            "tags": {"highway": "bus_stop", "name": "Null Island Stop"},
        },
        # 8. Out-of-Kerala coordinate (Bengaluru) -> rejected by boundary check
        {
            "type": "node",
            "id": 1006,
            "lat": 12.9716,
            "lon": 77.5946,
            "tags": {"highway": "bus_stop", "name": "Majestic Bengaluru"},
        },
    ],
}


def test_query_builder_supports_all_scopes_and_14_districts():
    qm = OverpassQueryManager()
    assert len(boundary_manager.list_districts()) == 14

    q_kl = qm.build_query("bus", scope="kerala")
    assert 'area["ISO3166-2"="IN-KL"]' in q_kl
    assert "highway" in q_kl

    q_ekm = qm.build_query("metro", scope="district", district="Ernakulam")
    assert "area(3603740342)->.target;" in q_ekm

    q_city = qm.build_query("ferry", scope="city", city="Kochi")
    assert '"Kochi"' in q_city

    q_bbox = qm.build_query("airport", scope="bbox", bbox=(9.8, 76.1, 10.2, 76.5))
    assert "(9.800000,76.100000,10.200000,76.500000)" in q_bbox


def test_kerala_boundary_validation_and_district_resolution():
    # Kochi inside Ernakulam
    assert boundary_manager.is_point_in_kerala(9.9816, 76.2999) is True
    assert boundary_manager.resolve_district(9.9816, 76.2999) == "Ernakulam"

    # Thiruvananthapuram
    assert boundary_manager.is_point_in_kerala(8.5241, 76.9366) is True
    assert boundary_manager.resolve_district(8.5241, 76.9366) == "Thiruvananthapuram"

    # Outside Kerala (Bengaluru & Chennai)
    assert boundary_manager.is_point_in_kerala(12.9716, 77.5946) is False
    assert boundary_manager.is_point_in_kerala(13.0827, 80.2707) is False


def test_parser_normalizer_and_validator_edge_cases():
    parser = OsmResponseParser()
    normalizer = OsmFacilityNormalizer()
    validator = FacilityValidator()

    elems = parser.parse_response(SAMPLE_OVERPASS_PAYLOAD, hint_category="bus")
    assert len(elems) == 8

    # Unnamed stop preserved as incomplete
    unnamed_norm = normalizer.normalize(elems[2])
    unnamed_val = validator.validate(unnamed_norm)
    assert unnamed_val.is_valid is True
    assert unnamed_val.data_quality_status == "incomplete"
    assert "missing_name" in unnamed_val.issues
    assert unnamed_val.verification_status == "osm_imported"

    # Missing tags handled gracefully
    empty_norm = normalizer.normalize(elems[3])
    empty_val = validator.validate(empty_norm)
    assert empty_val.is_valid is True
    assert empty_val.data_quality_status == "incomplete"

    # Invalid (0,0) rejected
    bad_coord_val = validator.validate(normalizer.normalize(elems[6]))
    assert bad_coord_val.is_valid is False

    # Outside Kerala rejected
    outside_val = validator.validate(normalizer.normalize(elems[7]))
    assert outside_val.is_valid is False
    assert outside_val.is_within_kerala is False


@pytest.mark.asyncio
async def test_overpass_client_caching_retries_timeouts_and_rate_limits(tmp_path):
    calls = {"count": 0}

    # 1. Successful call + cache hit test
    def ok_handler(request: httpx.Request) -> httpx.Response:
        calls["count"] += 1
        return httpx.Response(200, json={"version": 0.6, "elements": []})

    client = OverpassApiClient(
        transport=httpx.MockTransport(ok_handler),
        cache_dir=str(tmp_path / "cache"),
        cache_ttl_seconds=3600,
        min_request_interval=0.0,
        max_retries=1,
    )
    res1 = await client.fetch_elements("[out:json];node(1);out;")
    res2 = await client.fetch_elements("[out:json];node(1);out;")
    assert res1["elements"] == []
    assert res2["elements"] == []
    assert calls["count"] == 1  # Second call served from cache

    # 2. Rate limit 429 then recovery
    attempts = {"n": 0}

    def rate_limit_then_ok(request: httpx.Request) -> httpx.Response:
        attempts["n"] += 1
        if attempts["n"] == 1:
            return httpx.Response(429, headers={"Retry-After": "0"}, text="Too Many Requests")
        return httpx.Response(200, json={"version": 0.6, "elements": [{"type": "node", "id": 1, "lat": 10.0, "lon": 76.2}]})

    retry_client = OverpassApiClient(
        transport=httpx.MockTransport(rate_limit_then_ok),
        cache_dir=str(tmp_path / "cache2"),
        cache_ttl_seconds=0,
        min_request_interval=0.0,
        backoff_base=0.01,
        max_retries=2,
    )
    recovered = await retry_client.fetch_elements("[out:json];node(2);out;")
    assert len(recovered["elements"]) == 1
    assert attempts["n"] == 2

    # 3. Persistent 429 raises OverpassRateLimitError
    always_429 = OverpassApiClient(
        transport=httpx.MockTransport(lambda r: httpx.Response(429, text="Rate limited")),
        cache_ttl_seconds=0,
        min_request_interval=0.0,
        backoff_base=0.01,
        max_retries=1,
    )
    with pytest.raises(OverpassRateLimitError):
        await always_429.fetch_elements("[out:json];node(3);out;")

    # 4. Timeout / 504 raises OverpassTimeoutError
    always_504 = OverpassApiClient(
        transport=httpx.MockTransport(lambda r: httpx.Response(504, text="Gateway Timeout")),
        cache_ttl_seconds=0,
        min_request_interval=0.0,
        backoff_base=0.01,
        max_retries=1,
    )
    with pytest.raises(OverpassTimeoutError):
        await always_504.fetch_elements("[out:json];node(4);out;")

    # 5. HTTP 400 raises OverpassClientError
    bad_400 = OverpassApiClient(
        transport=httpx.MockTransport(lambda r: httpx.Response(400, text="Bad Overpass QL")),
        cache_ttl_seconds=0,
        min_request_interval=0.0,
        max_retries=0,
    )
    with pytest.raises(OverpassClientError):
        await bad_400.fetch_elements("invalid")


@pytest.mark.asyncio
async def test_full_pipeline_persistence_dedup_relationships_spatial_and_export(db_session, tmp_path):
    class MockSource:
        async def fetch_elements(self, query: str, **kwargs):
            # Return full mock elements on first category, empty on others
            if "highway" in query:
                return SAMPLE_OVERPASS_PAYLOAD
            return {"version": 0.6, "elements": []}

    pipeline = OsmIngestionPipeline(data_source=MockSource())
    job = await pipeline.create_import_job(
        db_session,
        scope="district",
        district="Ernakulam",
        categories=["bus", "railway"],
    )
    done_job = await pipeline.execute_job(db_session, job)
    assert done_job.status == "completed"
    # 8 elements total: 2 rejected (null island + Bengaluru), 6 persisted (node/1001, way/1001, node/1002, node/1003, node/1004, rel/5001)
    assert done_job.inserted_count == 6
    assert done_job.invalid_rejected_count == 2
    assert done_job.duplicate_flagged_count >= 1
    assert done_job.incomplete_count >= 2

    # Nearby spatial query around Vyttila
    nearby = await find_nearby_facilities(db_session, lat=9.9675, lon=76.3189, radius_km=1.0, limit=10)
    assert len(nearby) >= 3
    assert nearby[0][1] <= nearby[1][1]  # Ordered by ascending distance

    # Re-running same import updates cleanly instead of inserting duplicates
    job2 = await pipeline.create_import_job(
        db_session, scope="district", district="Ernakulam", categories=["bus"]
    )
    done_job2 = await pipeline.execute_job(db_session, job2)
    assert done_job2.inserted_count == 0
    assert done_job2.updated_count == 6

    # Export GeoJSON / CSV / JSON check
    exporter = FacilityExporter()
    facilities = [pair[0] for pair in nearby]
    geojson = exporter.to_geojson(facilities)
    assert geojson["type"] == "FeatureCollection"
    assert "OpenStreetMap" in geojson["metadata"]["attribution"]
    assert len(geojson["features"]) == len(facilities)
    csv_str = exporter.to_csv(facilities)
    assert "osm_type,osm_id" in csv_str
    json_out = exporter.to_json(facilities)
    assert json_out["metadata"]["count"] == len(facilities)
