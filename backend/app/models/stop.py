import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base

class Stop(Base):
    __tablename__ = 'stops'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200))
    name_ml = Column(String(200), nullable=True)
    latitude = Column(Float)
    longitude = Column(Float)
    geofence_radius = Column(Float, default=150.0)
    landmark = Column(String(200), nullable=True)
    district = Column(String(100), nullable=True)
    stop_type = Column(String(50), default='bus_stop')
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    route_stops = relationship("RouteStop", back_populates="stop")
    stop_times = relationship("StopTime", back_populates="stop")
    favorites = relationship("Favorite", back_populates="stop")
