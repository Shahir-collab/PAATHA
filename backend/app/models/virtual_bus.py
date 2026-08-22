import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, Integer, DateTime, Enum, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base
from .enums import BusTypeEnum, BusStateEnum, ConfidenceLevelEnum, DataSourceEnum

class VirtualBus(Base):
    __tablename__ = 'virtual_buses'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    display_id = Column(String(50), unique=True)
    route_id = Column(UUID(as_uuid=True), ForeignKey('routes.id'), nullable=True)
    service_id = Column(UUID(as_uuid=True), ForeignKey('services.id'), nullable=True)
    trip_id = Column(UUID(as_uuid=True), ForeignKey('trips.id'), nullable=True)
    latitude = Column(Float)
    longitude = Column(Float)
    speed = Column(Float, default=0.0)
    heading = Column(Float, default=0.0)
    next_stop_id = Column(UUID(as_uuid=True), ForeignKey('stops.id'), nullable=True)
    previous_stop_id = Column(UUID(as_uuid=True), ForeignKey('stops.id'), nullable=True)
    confidence = Column(Float, default=0.0)
    confidence_level = Column(Enum(ConfidenceLevelEnum), default=ConfidenceLevelEnum.UNKNOWN)
    contributor_count = Column(Integer, default=0)
    contributor_sessions = Column(JSON, default=[])
    state = Column(Enum(BusStateEnum), default=BusStateEnum.UNKNOWN)
    bus_type = Column(Enum(BusTypeEnum), default=BusTypeEnum.UNKNOWN)
    data_source = Column(Enum(DataSourceEnum), default=DataSourceEnum.DEMO)
    gps_accuracy_avg = Column(Float, nullable=True)
    last_stop_arrival = Column(DateTime, nullable=True)
    last_stop_departure = Column(DateTime, nullable=True)
    route_progress = Column(Float, nullable=True)
    estimated_delay_minutes = Column(Integer, default=0)
    last_updated = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    route = relationship("Route", back_populates="virtual_buses")
    service = relationship("Service", back_populates="virtual_buses")
    trip = relationship("Trip", back_populates="virtual_buses")
    next_stop = relationship("Stop", foreign_keys=[next_stop_id])
    previous_stop = relationship("Stop", foreign_keys=[previous_stop_id])
    events = relationship("BusEvent", back_populates="virtual_bus")
    journeys = relationship("Journey", back_populates="virtual_bus")
    incident_reports = relationship("IncidentReport", back_populates="virtual_bus")
