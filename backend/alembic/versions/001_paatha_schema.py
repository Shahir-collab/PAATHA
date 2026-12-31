"""PAATHA unified transport infrastructure and SRS schema migration

Revision ID: 001_paatha_schema
Revises:
Create Date: 2026-12-31 00:55:00
"""
from alembic import op
import sqlalchemy as sa
from app.core.database import Base
import app.models  # noqa: F401

revision = "001_paatha_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    # Create all new tables idempotently
    Base.metadata.create_all(bind=bind, checkfirst=True)

    # Upgrade pre-existing tables created by V1 prototype if columns are missing
    if bind.dialect.name == "postgresql":
        statements = [
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR(40) NOT NULL DEFAULT 'passenger'",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS device_id VARCHAR(120)",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS operator_id UUID",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS institution_id UUID",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS consent_flags JSON DEFAULT '{}'::json",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_deleted BOOLEAN DEFAULT FALSE",
            "ALTER TABLE users ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP",
            "ALTER TABLE stops ADD COLUMN IF NOT EXISTS aliases JSON DEFAULT '[]'::json",
            "ALTER TABLE stops ADD COLUMN IF NOT EXISTS stop_code VARCHAR(64)",
            "ALTER TABLE stops ADD COLUMN IF NOT EXISTS gtfs_stop_id VARCHAR(120)",
            "ALTER TABLE stops ADD COLUMN IF NOT EXISTS wheelchair_boarding VARCHAR(20) DEFAULT 'unknown'",
            "ALTER TABLE stops ADD COLUMN IF NOT EXISTS has_shelter BOOLEAN",
            "ALTER TABLE stops ADD COLUMN IF NOT EXISTS source VARCHAR(64) DEFAULT 'PAATHA'",
            "ALTER TABLE stops ADD COLUMN IF NOT EXISTS facility_id UUID",
            "ALTER TABLE routes ADD COLUMN IF NOT EXISTS short_name VARCHAR(80)",
            "ALTER TABLE routes ADD COLUMN IF NOT EXISTS mode VARCHAR(40) DEFAULT 'bus'",
            "ALTER TABLE routes ADD COLUMN IF NOT EXISTS operator_id UUID",
            "ALTER TABLE routes ADD COLUMN IF NOT EXISTS gtfs_route_id VARCHAR(120)",
            "ALTER TABLE routes ADD COLUMN IF NOT EXISTS base_fare_inr DOUBLE PRECISION",
            "ALTER TABLE routes ADD COLUMN IF NOT EXISTS source VARCHAR(80) DEFAULT 'PAATHA'",
            # Conditional PostGIS GEOGRAPHY(Point, 4326) column + GiST index + trigger when PostGIS is enabled
            """
            DO $$
            BEGIN
                IF EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'postgis') THEN
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'transport_facilities' AND column_name = 'geom'
                    ) THEN
                        ALTER TABLE transport_facilities ADD COLUMN geom geography(Point, 4326);
                        UPDATE transport_facilities
                        SET geom = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)::geography
                        WHERE geom IS NULL;
                    END IF;
                    IF NOT EXISTS (
                        SELECT 1 FROM pg_indexes
                        WHERE tablename = 'transport_facilities' AND indexname = 'idx_tf_geom_gist'
                    ) THEN
                        CREATE INDEX idx_tf_geom_gist ON transport_facilities USING GIST (geom);
                    END IF;
                END IF;
            END $$;
            """,
        ]
        for stmt in statements:
            op.execute(sa.text(stmt))


def downgrade() -> None:
    bind = op.get_bind()
    for tbl in [
        "privacy_requests",
        "audit_logs",
        "school_rider_access",
        "school_transport_routes",
        "sos_alerts",
        "trip_shares",
        "payment_records",
        "tickets",
        "community_reports",
        "disruption_alerts",
        "operator_incidents",
        "maintenance_records",
        "vehicles",
        "operators",
        "admin_boundaries",
        "facility_corrections",
        "osm_import_jobs",
        "facility_relationships",
        "transport_facilities",
    ]:
        op.execute(sa.text(f"DROP TABLE IF EXISTS {tbl} CASCADE"))
