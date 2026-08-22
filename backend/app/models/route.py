import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base

class Route(Base):
    __tablename__ = 'routes'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(300))
    origin = Column(String(200))
    destination = Column(String(200))
    via_text = Column(String(500), nullable=True)
    geometry = Column(JSON, nullable=True)
    distance_km = Column(Float, nullable=True)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    route_stops = relationship("RouteStop", back_populates="route")
    trips = relationship("Trip", back_populates="route")
    virtual_buses = relationship("VirtualBus", back_populates="route")
    favorites = relationship("Favorite", back_populates="route")

from .route_stop import RouteStop
