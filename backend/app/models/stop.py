import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime, ForeignKey, JSON, Uuid
from sqlalchemy.orm import relationship
from ..core.database import Base


class Stop(Base):
    __tablename__ = "stops"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(250), index=True)
    name_ml = Column(String(250), nullable=True)
    aliases = Column(JSON, default=list)
    stop_code = Column(String(64), nullable=True, index=True)
    gtfs_stop_id = Column(String(120), nullable=True, index=True)
    latitude = Column(Float, index=True)
    longitude = Column(Float, index=True)
    geofence_radius = Column(Float, default=150.0)
    landmark = Column(String(200), nullable=True)
    district = Column(String(100), nullable=True, index=True)
    stop_type = Column(String(50), default="bus_stop")
    wheelchair_boarding = Column(String(20), default="unknown")
    has_shelter = Column(Boolean, nullable=True)
    source = Column(String(64), default="PAATHA")
    facility_id = Column(Uuid(as_uuid=True), ForeignKey("transport_facilities.id"), nullable=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    route_stops = relationship("RouteStop", back_populates="stop")
    stop_times = relationship("StopTime", back_populates="stop")
    favorites = relationship("Favorite", back_populates="stop")
