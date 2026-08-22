import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime, Enum, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base
from .enums import MotionStateEnum

class Telemetry(Base):
    __tablename__ = 'telemetry'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(String(100), index=True)
    journey_id = Column(UUID(as_uuid=True), ForeignKey('journeys.id'), nullable=True)
    latitude = Column(Float)
    longitude = Column(Float)
    speed = Column(Float, nullable=True)
    heading = Column(Float, nullable=True)
    accuracy = Column(Float, nullable=True)
    altitude = Column(Float, nullable=True)
    motion_state = Column(Enum(MotionStateEnum), default=MotionStateEnum.UNKNOWN)
    battery_level = Column(Float, nullable=True)
    is_charging = Column(Boolean, nullable=True)
    network_type = Column(String(20), nullable=True)
    timestamp = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_session_timestamp', 'session_id', 'timestamp'),
    )
    
    journey = relationship("Journey", back_populates="telemetry")
