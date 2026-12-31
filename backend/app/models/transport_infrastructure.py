import uuid
from datetime import datetime
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import relationship
from ..core.database import Base


class TransportFacility(Base):
    """
    Core OpenStreetMap / multimodal transport infrastructure facility entity for PAATHA.
    Uses composite (osm_type, osm_id) as unique OSM source key so nodes, ways, and relations
    never collide on numeric IDs.
    """

    __tablename__ = "transport_facilities"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    osm_type = Column(String(16), nullable=False)  # node | way | relation
    osm_id = Column(BigInteger, nullable=False)

    name = Column(String(300), nullable=True, index=True)
    name_normalized = Column(String(300), nullable=True, index=True)
    local_name = Column(String(300), nullable=True, index=True)  # e.g. Malayalam name:ml
    alt_name = Column(String(300), nullable=True)

    transport_category = Column(String(50), nullable=False, index=True)
    facility_type = Column(String(80), nullable=False, index=True)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    geom_geojson = Column(JSON, nullable=True)

    address = Column(String(500), nullable=True)
    district = Column(String(100), nullable=True, index=True)
    city = Column(String(150), nullable=True, index=True)
    operator = Column(String(250), nullable=True)
    network = Column(String(250), nullable=True)
    accessibility_info = Column(JSON, default=dict)

    source = Column(String(120), default="OpenStreetMap (Overpass API)", nullable=False)
    source_attribution = Column(String(255), default="© OpenStreetMap contributors (ODbL)", nullable=False)
    osm_tags = Column(JSON, default=dict, nullable=False)
    osm_version = Column(Integer, nullable=True)
    osm_changeset = Column(BigInteger, nullable=True)

    last_osm_update_timestamp = Column(DateTime(timezone=True), nullable=True)
    last_imported_timestamp = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    # IMPORTANT: OSM imports default to 'osm_imported' — never 'admin_verified' or 'operator_verified'
    verification_status = Column(String(40), default="osm_imported", nullable=False, index=True)
    data_quality_status = Column(String(30), default="incomplete", nullable=False, index=True)
    data_quality_score = Column(Float, default=0.0, nullable=False)
    quality_issues = Column(JSON, default=list)

    is_within_kerala = Column(Boolean, default=True, nullable=False, index=True)

    possible_duplicate_of_id = Column(
        Uuid(as_uuid=True), ForeignKey("transport_facilities.id"), nullable=True
    )
    duplicate_review_status = Column(String(30), default="none", nullable=False, index=True)

    gtfs_stop_id = Column(String(120), nullable=True, index=True)
    stop_code = Column(String(64), nullable=True, index=True)
    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("osm_type", "osm_id", name="uq_facility_osm_source"),
        Index("idx_tf_lat_lon", "latitude", "longitude"),
        Index("idx_tf_cat_district", "transport_category", "district"),
        Index("idx_tf_verif_quality", "verification_status", "data_quality_status"),
    )

    possible_duplicate_of = relationship(
        "TransportFacility", remote_side=[id], foreign_keys=[possible_duplicate_of_id]
    )
    corrections = relationship("FacilityCorrection", back_populates="facility")


class FacilityRelationship(Base):
    """
    Explicit relationships between transport facilities derived from OSM relations
    (e.g., public_transport=stop_area) or verified operator/admin mapping.
    Relationships are never fabricated solely from proximity.
    """

    __tablename__ = "facility_relationships"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    parent_facility_id = Column(
        Uuid(as_uuid=True), ForeignKey("transport_facilities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    child_facility_id = Column(
        Uuid(as_uuid=True), ForeignKey("transport_facilities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    relationship_type = Column(String(60), nullable=False)
    source = Column(String(60), default="osm_relation", nullable=False)
    osm_relation_id = Column(BigInteger, nullable=True)
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "parent_facility_id",
            "child_facility_id",
            "relationship_type",
            name="uq_facility_relationship",
        ),
    )


class OsmImportJob(Base):
    """Audit and execution log for Overpass API / OSM data extraction and sync runs."""

    __tablename__ = "osm_import_jobs"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scope = Column(String(30), nullable=False, index=True)  # kerala | district | city | bbox
    district = Column(String(100), nullable=True, index=True)
    city = Column(String(150), nullable=True)
    bbox = Column(JSON, nullable=True)
    categories = Column(JSON, default=list)
    data_source = Column(String(80), default="overpass", nullable=False)
    status = Column(String(30), default="queued", nullable=False, index=True)

    total_fetched = Column(Integer, default=0)
    inserted_count = Column(Integer, default=0)
    updated_count = Column(Integer, default=0)
    skipped_count = Column(Integer, default=0)
    duplicate_flagged_count = Column(Integer, default=0)
    invalid_rejected_count = Column(Integer, default=0)
    incomplete_count = Column(Integer, default=0)

    category_breakdown = Column(JSON, default=dict)
    error_message = Column(Text, nullable=True)
    is_scheduled = Column(Boolean, default=False)
    retry_of_job_id = Column(Uuid(as_uuid=True), nullable=True)
    triggered_by_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)

    started_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)


class FacilityCorrection(Base):
    """
    Tracks community-submitted suggestions and admin/operator facility corrections & verifications.
    Implements BR-010: user corrections are suggestions until verified by an authorised source.
    """

    __tablename__ = "facility_corrections"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    facility_id = Column(
        Uuid(as_uuid=True), ForeignKey("transport_facilities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    submitted_by_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    submission_role = Column(String(40), default="passenger", nullable=False)
    proposed_changes = Column(JSON, default=dict, nullable=False)
    reason = Column(Text, nullable=True)
    status = Column(String(30), default="pending_review", nullable=False, index=True)
    reviewed_by_user_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    review_notes = Column(Text, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    facility = relationship("TransportFacility", back_populates="corrections")


class AdminBoundary(Base):
    """Verified administrative boundaries (Kerala State & 14 Kerala Districts) from OSM."""

    __tablename__ = "admin_boundaries"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    osm_type = Column(String(16), default="relation", nullable=False)
    osm_id = Column(BigInteger, unique=True, nullable=False)
    overpass_area_id = Column(BigInteger, unique=True, nullable=False)
    name = Column(String(150), nullable=False, index=True)
    name_ml = Column(String(200), nullable=True)
    admin_level = Column(Integer, nullable=False, index=True)  # 4=State, 5=District
    wikidata = Column(String(40), nullable=True)
    bbox = Column(JSON, nullable=False)  # [south, west, north, east]
    centroid_lat = Column(Float, nullable=False)
    centroid_lon = Column(Float, nullable=False)
    geometry_geojson = Column(JSON, nullable=False)
    source_attribution = Column(String(255), default="© OpenStreetMap contributors (ODbL)")
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
