"""
End-to-end API tests covering Transport Infrastructure v1 endpoints, RBAC permissions,
pagination, filtering, and SRS v1.1 acceptance criteria (AC-01 through AC-18).
"""

from datetime import datetime, timezone
import uuid
import pytest

from app.core.security import hash_password
from app.models.route import Route
from app.models.srs_domain import Operator
from app.models.transport_infrastructure import OsmImportJob, TransportFacility
from app.models.user import User


async def _create_user_and_token(api_client, db_session, *, email: str, role: str, password: str = "Secret123!"):
    user = User(
        id=uuid.uuid4(),
        name=role.title(),
        email=email,
        password_hash=hash_password(password),
        role=role,
        is_guest=False,
    )
    db_session.add(user)
    await db_session.commit()
    resp = await api_client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    return user, resp.json()["access_token"]


async def _seed_facilities(db_session):
    now = datetime.now(timezone.utc)
    f1 = TransportFacility(
        id=uuid.uuid4(),
        osm_type="node",
        osm_id=9001,
        name="Aluva Metro Station",
        name_normalized="aluva metro station",
        local_name="ആലുവ മെട്രോ സ്റ്റേഷൻ",
        transport_category="metro",
        facility_type="metro_station",
        latitude=10.1099,
        longitude=76.3495,
        district="Ernakulam",
        city="Aluva",
        operator="KMRL",
        accessibility_info={"wheelchair": "yes", "step_free": True},
        osm_tags={"railway": "station", "station": "subway"},
        last_imported_timestamp=now,
        verification_status="osm_imported",
        data_quality_status="excellent",
        data_quality_score=0.95,
        stop_code="ALVA",
    )
    f2 = TransportFacility(
        id=uuid.uuid4(),
        osm_type="node",
        osm_id=9002,
        name="Vyttila Water Metro Terminal",
        name_normalized="vyttila water metro terminal",
        local_name="വൈറ്റില വാട്ടർ മെട്രോ",
        transport_category="ferry",
        facility_type="ferry_terminal",
        latitude=9.9672,
        longitude=76.3185,
        district="Ernakulam",
        city="Kochi",
        operator="KWML",
        accessibility_info={"wheelchair": "yes", "step_free": True},
        osm_tags={"amenity": "ferry_terminal"},
        last_imported_timestamp=now,
        verification_status="osm_imported",
        data_quality_status="good",
        data_quality_score=0.80,
        possible_duplicate_of_id=f1.id,
        duplicate_review_status="flagged",
    )
    f3 = TransportFacility(
        id=uuid.uuid4(),
        osm_type="node",
        osm_id=9003,
        name="Thampanoor KSRTC Terminal",
        name_normalized="thampanoor ksrtc terminal",
        local_name="തമ്പാനൂർ കെ.എസ്.ആർ.ടി.സി",
        transport_category="bus",
        facility_type="bus_station",
        latitude=8.4875,
        longitude=76.9525,
        district="Thiruvananthapuram",
        city="Thiruvananthapuram",
        operator="KSRTC",
        accessibility_info={"wheelchair": "unknown", "step_free": None},
        osm_tags={"amenity": "bus_station"},
        last_imported_timestamp=now,
        verification_status="osm_imported",
        data_quality_status="good",
        data_quality_score=0.85,
    )
    db_session.add_all([f1, f2, f3])
    db_session.add(
        Route(
            id=uuid.uuid4(),
            name="Aluva - Vyttila Express Corridor",
            mode="metro",
            origin="Aluva",
            destination="Vyttila",
            distance_km=18.5,
            base_fare_inr=40.0,
            source="GTFS:KMRLOpenData",
        )
    )
    await db_session.commit()
    return f1, f2, f3


@pytest.mark.asyncio
async def test_health_and_root_endpoints(api_client):
    r_root = await api_client.get("/")
    assert r_root.status_code == 200
    assert "PAATHA" in r_root.json()["name"]

    r_health = await api_client.get("/api/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_transport_facilities_filters_pagination_search_nearby_and_exports(api_client, db_session):
    f1, f2, f3 = await _seed_facilities(db_session)

    # Filter by district + pagination
    res = await api_client.get("/api/v1/transport/facilities/?district=Ernakulam&page=1&page_size=1")
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 2
    assert len(body["items"]) == 1
    assert body["items"][0]["verification_status"] == "osm_imported"

    # Filter by bbox (Ernakulam area)
    bbox_res = await api_client.get("/api/v1/transport/facilities/?bbox=9.90,76.25,10.15,76.40")
    assert bbox_res.status_code == 200
    assert bbox_res.json()["total"] == 2

    # Search in English & Malayalam
    ml_res = await api_client.get("/api/v1/transport/facilities/search/?q=ആലുവ")
    assert ml_res.status_code == 200
    assert ml_res.json()["count"] == 1
    assert ml_res.json()["items"][0]["id"] == str(f1.id)

    # Nearby query
    near_res = await api_client.get("/api/v1/transport/facilities/nearby/?lat=10.11&lon=76.35&radius_km=2")
    assert near_res.status_code == 200
    assert near_res.json()["items"][0]["id"] == str(f1.id)

    # Detail, categories, 14 districts, statistics, coverage
    det = await api_client.get(f"/api/v1/transport/facilities/{f1.id}/")
    assert det.status_code == 200
    assert det.json()["osm_tags"]["station"] == "subway"

    dists = await api_client.get("/api/v1/transport/districts/")
    assert dists.status_code == 200
    assert len(dists.json()["districts"]) == 14

    stats = await api_client.get("/api/v1/transport/statistics/")
    assert stats.status_code == 200
    assert stats.json()["total_facilities"] == 3

    cov = await api_client.get("/api/v1/transport/coverage/")
    assert cov.status_code == 200
    assert len(cov.json()["districts"]) == 14

    # GeoJSON & CSV export
    geojson_res = await api_client.get("/api/v1/transport/facilities/export/?format=geojson&district=Ernakulam")
    assert geojson_res.status_code == 200
    assert geojson_res.json()["type"] == "FeatureCollection"
    assert len(geojson_res.json()["features"]) == 2

    csv_res = await api_client.get("/api/v1/transport/facilities/export/?format=csv")
    assert csv_res.status_code == 200
    assert "Aluva Metro Station" in csv_res.text


@pytest.mark.asyncio
async def test_admin_permissions_verification_and_duplicate_resolution(api_client, db_session):
    f1, f2, _ = await _seed_facilities(db_session)
    _, passenger_token = await _create_user_and_token(api_client, db_session, email="pax@paatha.org", role="passenger")
    _, admin_token = await _create_user_and_token(api_client, db_session, email="adm@paatha.org", role="admin")

    # Unauthenticated & passenger blocked on admin endpoints
    unauth = await api_client.post("/api/v1/admin/osm/import/", json={"scope": "district", "district": "Ernakulam"})
    assert unauth.status_code == 401

    forbidden = await api_client.post(
        "/api/v1/admin/osm/import/",
        json={"scope": "district", "district": "Ernakulam"},
        headers={"Authorization": f"Bearer {passenger_token}"},
    )
    assert forbidden.status_code == 403

    # Admin verifies facility
    ver = await api_client.post(
        f"/api/v1/admin/transport/facilities/{f1.id}/verify/",
        json={"verification_status": "admin_verified"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert ver.status_code == 200
    assert ver.json()["verification_status"] == "admin_verified"

    # Admin reviews & resolves duplicate
    dups = await api_client.get("/api/v1/admin/osm/duplicates/", headers={"Authorization": f"Bearer {admin_token}"})
    assert dups.status_code == 200
    assert dups.json()["total"] == 1

    res_dup = await api_client.post(
        f"/api/v1/admin/osm/duplicates/{f2.id}/resolve/",
        json={"action": "mark_distinct"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res_dup.status_code == 200
    assert res_dup.json()["duplicate_review_status"] == "marked_distinct"


@pytest.mark.asyncio
async def test_srs_planner_ticketing_safety_school_and_bulk_import(api_client, db_session):
    await _seed_facilities(db_session)
    pax_user, pax_token = await _create_user_and_token(api_client, db_session, email="u1@paatha.org", role="passenger")
    guard_user, guard_token = await _create_user_and_token(api_client, db_session, email="g1@paatha.org", role="passenger")
    _, cond_token = await _create_user_and_token(api_client, db_session, email="c1@paatha.org", role="conductor")
    _, coord_token = await _create_user_and_token(api_client, db_session, email="sc@paatha.org", role="institution_coordinator")
    _, op_token = await _create_user_and_token(api_client, db_session, email="op@paatha.org", role="operator_admin")

    # 1. Multimodal Journey Planner (AC-01, AC-02, AC-03, AC-12)
    plan = await api_client.post(
        "/api/v1/planner/plan/",
        json={"origin_query": "Aluva", "dest_query": "Vyttila", "departure_hour": 22, "sort_by": "fastest"},
    )
    assert plan.status_code == 200
    pdata = plan.json()
    assert pdata["found"] is True
    assert len(pdata["options"]) >= 1
    assert pdata["options"][0]["last_service_warning"] is not None

    # SMS / IVR Stop-code lookup (AC-14)
    sms_ok = await api_client.get("/api/v1/planner/sms-departures/?stop_code=ALVA")
    assert sms_ok.status_code == 200
    assert sms_ok.json()["found"] is True
    sms_unknown = await api_client.get("/api/v1/planner/sms-departures/?stop_code=NO_SUCH_CODE")
    assert sms_unknown.json()["found"] is False

    # 2. Ticketing Idempotency & No Reuse (AC-05, FR-053)
    op = Operator(
        id=uuid.uuid4(),
        name="KMRL Test",
        operator_type="metro",
        supports_ticketing=True,
        verification_status="operator_verified",
    )
    db_session.add(op)
    await db_session.commit()

    buy1 = await api_client.post(
        "/api/v1/ticketing/purchase/",
        json={
            "operator_id": str(op.id),
            "origin_name": "Aluva",
            "destination_name": "Vyttila",
            "fare_amount_inr": 40,
            "idempotency_key": "idem-key-123456",
        },
        headers={"Authorization": f"Bearer {pax_token}"},
    )
    assert buy1.status_code == 200
    ticket_code = buy1.json()["ticket"]["ticket_code"]

    buy_retry = await api_client.post(
        "/api/v1/ticketing/purchase/",
        json={
            "operator_id": str(op.id),
            "origin_name": "Aluva",
            "destination_name": "Vyttila",
            "fare_amount_inr": 40,
            "idempotency_key": "idem-key-123456",
        },
        headers={"Authorization": f"Bearer {pax_token}"},
    )
    assert buy_retry.json()["idempotent_replay"] is True
    assert buy_retry.json()["ticket"]["ticket_code"] == ticket_code

    val1 = await api_client.post(
        "/api/v1/ticketing/validate/",
        json={"ticket_code": ticket_code},
        headers={"Authorization": f"Bearer {cond_token}"},
    )
    assert val1.status_code == 200
    val2 = await api_client.post(
        "/api/v1/ticketing/validate/",
        json={"ticket_code": ticket_code},
        headers={"Authorization": f"Bearer {cond_token}"},
    )
    assert val2.status_code == 409  # Reuse prevented!

    # 3. Safety: Community reports labelled unverified (AC-15), Trip share revocation (AC-13), SOS consent (AC-17)
    cr = await api_client.post(
        "/api/v1/safety/community-reports/",
        json={"report_type": "delay", "description": "Heavy rain at Edappally"},
        headers={"Authorization": f"Bearer {pax_token}"},
    )
    assert cr.status_code == 201
    assert cr.json()["verification_label"] == "unverified"

    ts = await api_client.post(
        "/api/v1/safety/trip-share/",
        json={"recipient_label": "Family", "latitude": 10.0, "longitude": 76.3},
        headers={"Authorization": f"Bearer {pax_token}"},
    )
    share_tok = ts.json()["token"]
    assert (await api_client.get(f"/api/v1/safety/trip-share/{share_tok}/")).status_code == 200
    await api_client.post(
        f"/api/v1/safety/trip-share/{share_tok}/revoke/",
        headers={"Authorization": f"Bearer {pax_token}"},
    )
    assert (await api_client.get(f"/api/v1/safety/trip-share/{share_tok}/")).status_code == 410

    sos_no_consent = await api_client.post(
        "/api/v1/safety/sos/",
        json={"recipients": ["Mom"], "consent_confirmed": False},
        headers={"Authorization": f"Bearer {pax_token}"},
    )
    assert sos_no_consent.status_code == 400

    # 4. School transport isolation (AC-08)
    inst = Operator(id=uuid.uuid4(), name="Kochi Model School", operator_type="institution")
    db_session.add(inst)
    await db_session.commit()

    sr = await api_client.post(
        "/api/v1/school/routes/",
        json={"institution_id": str(inst.id), "route_name": "Campus Bus 1"},
        headers={"Authorization": f"Bearer {coord_token}"},
    )
    assert sr.status_code == 201
    sr_id = sr.json()["id"]

    await api_client.post(
        "/api/v1/school/riders/",
        json={"school_route_id": sr_id, "guardian_user_id": str(guard_user.id), "student_alias": "Student A"},
        headers={"Authorization": f"Bearer {coord_token}"},
    )
    # Unrelated passenger denied
    assert (await api_client.get("/api/v1/school/routes/", headers={"Authorization": f"Bearer {pax_token}"})).status_code == 403
    # Authorised guardian allowed
    assert (await api_client.get("/api/v1/school/routes/", headers={"Authorization": f"Bearer {guard_token}"})).status_code == 200

    # 5. Bulk CSV import rejects bad rows without modifying DB (AC-18)
    bad_csv = "name,origin,destination,mode,distance_km\nGood,A,B,bus,10\nBad,,C,rocket,-5"
    bulk_res = await api_client.post(
        "/api/v1/fleet/bulk-import/",
        json={"csv_content": bad_csv, "dry_run": False},
        headers={"Authorization": f"Bearer {op_token}"},
    )
    assert bulk_res.status_code == 200
    assert bulk_res.json()["accepted"] is False
    assert bulk_res.json()["published_count"] == 0
    assert len(bulk_res.json()["row_errors"]) == 1

    # 6. DPDP account deletion workflow (FR-006)
    del_res = await api_client.post(
        "/api/auth/privacy-request",
        json={"request_type": "deletion"},
        headers={"Authorization": f"Bearer {pax_token}"},
    )
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "completed"
