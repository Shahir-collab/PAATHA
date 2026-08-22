import uuid
from datetime import datetime
from sqlalchemy import Column, Float, DateTime, Enum, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base
from .enums import EventTypeEnum

class BusEvent(Base):
    __tablename__ = 'bus_events'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    virtual_bus_id = Column(UUID(as_uuid=True), ForeignKey('virtual_buses.id'))
    event_type = Column(Enum(EventTypeEnum))
    stop_id = Column(UUID(as_uuid=True), ForeignKey('stops.id'), nullable=True)
    latitude = Column(Float)
    longitude = Column(Float)
    timestamp = Column(DateTime)
    confidence = Column(Float, default=0.0)
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    virtual_bus = relationship("VirtualBus", back_populates="events")
    stop = relationship("Stop")
