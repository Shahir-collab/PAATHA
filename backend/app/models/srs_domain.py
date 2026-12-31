import uuid
from datetime import datetime
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    Uuid,
)
from ..core.database import Base


class Operator(Base):
    """Transport operator or institution authorised in PAATHA (KSRTC, KMRL, private, school/college)."""

    __tablename__ = "operators"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False, unique=True, index=True)
    short_code = Column(String(40), nullable=True, index=True)
    operator_type = Column(String(50), nullable=False, index=True)  # state_bus | private_bus | metro | railway | ferry | taxi_auto | institution | airline_partner
    district = Column(String(100), nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(40), nullable=True)
    verification_status = Column(String(40), default="pending", nullable=False)
    supports_live_tracking = Column(Boolean, default=False)
    supports_ticketing = Column(Boolean, default=False)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class Vehicle(Base):
    """Fleet vehicle profile and GNSS/LoRa/AIS-140 tracker binding (SRS FR-080, 7.1)."""

    __tablename__ = "vehicles"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    operator_id = Column(Uuid(as_uuid=True), ForeignKey("operators.id"), nullable=True, index=True)
    registration_number = Column(String(50), unique=True, nullable=False, index=True)
    vehicle_type = Column(String(60), nullable=False)
    mode = Column(String(40), default="bus", nullable=False)
    capacity = Column(Integer, default=40)
    wheelchair_accessible = Column(Boolean, nullable=True)  # BR-013: None = unknown
    tracker_device_id = Column(String(100), nullable=True, index=True)
    tracker_type = Column(String(40), default="driver_app")  # driver_app | gps_cellular | ais140 | lora_hybrid
    telemetry_interval_seconds = Column(Integer, default=15)
    operational_status = Column(String(30), default="active", index=True)  # active | maintenance | inactive
    odometer_km = Column(Float, default=0.0)
    last_telemetry_at = Column(DateTime(timezone=True), nullable=True)
    assigned_driver_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    assigned_route_id = Column(Uuid(as_uuid=True), ForeignKey("routes.id"), nullable=True)
    qr_verification_code = Column(String(100), nullable=True, unique=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class MaintenanceRecord(Base):
    """Vehicle inspection, maintenance, repair, and fuel/energy logs (SRS FR-083, FR-084, 7.3)."""

    __tablename__ = "maintenance_records"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(Uuid(as_uuid=True), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True)
    record_type = Column(String(40), nullable=False)  # inspection | maintenance | repair | fuel_log
    service_date = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    odometer_km = Column(Float, nullable=True)
    issue_description = Column(Text, nullable=True)
    parts_used = Column(Text, nullable=True)
    cost_inr = Column(Float, default=0.0)
    fuel_liters = Column(Float, nullable=True)
    workshop = Column(String(200), nullable=True)
    responsible_staff = Column(String(150), nullable=True)
    downtime_hours = Column(Float, default=0.0)
    next_due_date = Column(DateTime(timezone=True), nullable=True)
    recorded_by_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class OperatorIncident(Base):
    """Fleet breakdowns, accidents, and operational incident logs (SRS FR-086, 7.3)."""

    __tablename__ = "operator_incidents"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    operator_id = Column(Uuid(as_uuid=True), ForeignKey("operators.id"), nullable=True)
    vehicle_id = Column(Uuid(as_uuid=True), ForeignKey("vehicles.id"), nullable=True, index=True)
    incident_type = Column(String(60), nullable=False)
    severity = Column(String(30), default="medium")
    description = Column(Text, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    status = Column(String(30), default="open", index=True)  # open | investigating | resolved
    response_actions = Column(Text, nullable=True)
    closure_notes = Column(Text, nullable=True)
    reported_by_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class DisruptionAlert(Base):
    """
    Verified disruption alerts for floods, landslides, ghat closures, hartals, festival diversions (FR-110, BR-011).
    Every disruption alert must carry a source and expiry.
    """

    __tablename__ = "disruption_alerts"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    alert_type = Column(String(60), nullable=False, index=True)
    title = Column(String(250), nullable=False)
    title_ml = Column(String(250), nullable=True)
    description = Column(Text, nullable=False)
    affected_district = Column(String(100), nullable=True, index=True)
    affected_area = Column(String(250), nullable=True)
    affected_route_id = Column(Uuid(as_uuid=True), ForeignKey("routes.id"), nullable=True)
    source = Column(String(200), nullable=False)  # Required by BR-011
    severity = Column(String(30), default="moderate")
    starts_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)  # Required by BR-011
    is_active = Column(Boolean, default=True, index=True)
    created_by_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class CommunityReport(Base):
    """
    Passenger community reports (FR-127, FR-128, BR-012):
    Always labelled unverified, auto-expire, rate-limited, reporter identity never exposed.
    """

    __tablename__ = "community_reports"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_type = Column(String(60), nullable=False, index=True)
    facility_id = Column(Uuid(as_uuid=True), ForeignKey("transport_facilities.id"), nullable=True)
    route_id = Column(Uuid(as_uuid=True), ForeignKey("routes.id"), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    reporter_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    verification_label = Column(String(40), default="unverified", nullable=False)
    corroboration_count = Column(Integer, default=1)
    status = Column(String(30), default="active", index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class Ticket(Base):
    """
    Capability-gated digital ticket wallet & QR validation (FR-050..057, BR-001, BR-004).
    Never marks external bookings confirmed without partner/gateway confirmation.
    """

    __tablename__ = "tickets"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_code = Column(String(80), unique=True, nullable=False, index=True)
    user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    operator_id = Column(Uuid(as_uuid=True), ForeignKey("operators.id"), nullable=True)
    route_id = Column(Uuid(as_uuid=True), ForeignKey("routes.id"), nullable=True)
    origin_name = Column(String(200), nullable=False)
    destination_name = Column(String(200), nullable=False)
    pass_type = Column(String(40), default="single_trip")  # single_trip | daily_pass | weekly_pass | monthly_pass
    fare_amount_inr = Column(Float, nullable=False)
    payment_method = Column(String(40), default="upi_gateway")  # upi_gateway | cash | smart_card
    status = Column(String(30), default="pending", index=True)  # pending | confirmed | used | cancelled | expired
    valid_from = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    valid_until = Column(DateTime(timezone=True), nullable=False)
    validated_at = Column(DateTime(timezone=True), nullable=True)
    validated_by_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    qr_payload = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class PaymentRecord(Base):
    """Gateway payment transaction ledger (FR-060..064). Stores gateway references only — zero raw card credentials."""

    __tablename__ = "payment_records"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id = Column(Uuid(as_uuid=True), ForeignKey("tickets.id"), nullable=True, index=True)
    user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False)
    idempotency_key = Column(String(120), unique=True, nullable=False)
    provider_name = Column(String(80), default="approved_gateway_sandbox", nullable=False)
    provider_reference = Column(String(120), nullable=True)
    amount_inr = Column(Float, nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    status = Column(String(30), default="pending", nullable=False)  # pending | succeeded | failed | refunded
    refund_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)


class TripShare(Base):
    """Time-limited, revocable live trip share token (FR-116, AC-13)."""

    __tablename__ = "trip_shares"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    token = Column(String(100), unique=True, nullable=False, index=True)
    user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False)
    journey_id = Column(Uuid(as_uuid=True), ForeignKey("journeys.id"), nullable=True)
    recipient_label = Column(String(150), nullable=True)
    last_latitude = Column(Float, nullable=True)
    last_longitude = Column(Float, nullable=True)
    last_location_at = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class SosAlert(Base):
    """In-app SOS workflow with explicit consent & regional verified contacts (FR-091, FR-093, AC-17)."""

    __tablename__ = "sos_alerts"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False)
    vehicle_id = Column(Uuid(as_uuid=True), ForeignKey("vehicles.id"), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    recipients = Column(JSON, default=list)
    shared_payload = Column(JSON, default=dict)
    consent_confirmed = Column(Boolean, default=False, nullable=False)
    status = Column(String(30), default="triggered")
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class SchoolTransportRoute(Base):
    """Institution school/college bus route strictly isolated to authorised institutions/guardians (FR-070..074, BR-005)."""

    __tablename__ = "school_transport_routes"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id = Column(Uuid(as_uuid=True), ForeignKey("operators.id"), nullable=False, index=True)
    route_name = Column(String(200), nullable=False)
    vehicle_id = Column(Uuid(as_uuid=True), ForeignKey("vehicles.id"), nullable=True)
    driver_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    stops_json = Column(JSON, default=list)
    schedule_time = Column(String(40), nullable=True)
    current_trip_status = Column(String(40), default="scheduled")
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class SchoolRiderAccess(Base):
    """Guardian-to-student authorization link for school/college transport (AC-08)."""

    __tablename__ = "school_rider_access"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    school_route_id = Column(Uuid(as_uuid=True), ForeignKey("school_transport_routes.id", ondelete="CASCADE"), nullable=False, index=True)
    guardian_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    student_alias = Column(String(120), nullable=False)
    boarding_stop = Column(String(150), nullable=True)
    last_boarding_event = Column(String(60), nullable=True)
    last_event_at = Column(DateTime(timezone=True), nullable=True)
    parental_consent_verified = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)


class AuditLog(Base):
    """Tamper-evident style audit trail for admin, fare, route, and verification actions (FR-105, 11.1)."""

    __tablename__ = "audit_logs"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    actor_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True)
    actor_role = Column(String(40), nullable=False)
    action = Column(String(120), nullable=False, index=True)
    resource_type = Column(String(80), nullable=False)
    resource_id = Column(String(120), nullable=True)
    details = Column(JSON, default=dict)
    ip_address = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, index=True)


class PrivacyRequest(Base):
    """DPDP account deletion and data export requests (FR-006, 9.3, 11.2)."""

    __tablename__ = "privacy_requests"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    request_type = Column(String(40), nullable=False)  # deletion | export | consent_update
    status = Column(String(30), default="completed", nullable=False)
    notes = Column(Text, nullable=True)
    requested_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    processed_at = Column(DateTime(timezone=True), default=datetime.utcnow)
