import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from ..core.database import Base

class TrafficEvent(Base):
    __tablename__ = 'traffic_events'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    road_segment = Column(String(200))
    latitude = Column(Float)
    longitude = Column(Float)
    status = Column(String(50))
    confidence = Column(Float)
    source = Column(String(50))
    estimated_delay_minutes = Column(Integer, default=0)
    affected_buses = Column(JSON, default=[])
    timestamp = Column(DateTime)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
