import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Float, Integer, Boolean, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base
from .enums import IncidentTypeEnum

class IncidentReport(Base):
    __tablename__ = 'incident_reports'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(String(100), nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    virtual_bus_id = Column(UUID(as_uuid=True), ForeignKey('virtual_buses.id'), nullable=True)
    incident_type = Column(Enum(IncidentTypeEnum))
    description = Column(Text, nullable=True)
    latitude = Column(Float)
    longitude = Column(Float)
    verification_count = Column(Integer, default=1)
    confidence = Column(Float, default=0.3)
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="incident_reports")
    virtual_bus = relationship("VirtualBus", back_populates="incident_reports")
