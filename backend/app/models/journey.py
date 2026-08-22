import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base
from .enums import JourneyStatusEnum

class Journey(Base):
    __tablename__ = 'journeys'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    session_id = Column(String(100))
    trip_id = Column(UUID(as_uuid=True), ForeignKey('trips.id'), nullable=True)
    virtual_bus_id = Column(UUID(as_uuid=True), ForeignKey('virtual_buses.id'), nullable=True)
    origin_stop_id = Column(UUID(as_uuid=True), ForeignKey('stops.id'), nullable=True)
    destination_stop_id = Column(UUID(as_uuid=True), ForeignKey('stops.id'), nullable=True)
    started_at = Column(DateTime)
    ended_at = Column(DateTime, nullable=True)
    status = Column(Enum(JourneyStatusEnum), default=JourneyStatusEnum.ACTIVE)
    detected_bus_type = Column(String(50), nullable=True)
    confidence = Column(Float, default=0.0)
    exit_method = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="journeys")
    trip = relationship("Trip", back_populates="journeys")
    virtual_bus = relationship("VirtualBus", back_populates="journeys")
    origin_stop = relationship("Stop", foreign_keys=[origin_stop_id])
    destination_stop = relationship("Stop", foreign_keys=[destination_stop_id])
    telemetry = relationship("Telemetry", back_populates="journey")

from .telemetry import Telemetry as TelemetryPoint
from .telemetry import Telemetry

