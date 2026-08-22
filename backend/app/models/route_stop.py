import uuid
from sqlalchemy import Column, Float, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base

class RouteStop(Base):
    __tablename__ = 'route_stops'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    route_id = Column(UUID(as_uuid=True), ForeignKey('routes.id'))
    stop_id = Column(UUID(as_uuid=True), ForeignKey('stops.id'))
    sequence = Column(Integer)
    distance_from_start_km = Column(Float, nullable=True)
    scheduled_arrival_offset_minutes = Column(Integer, nullable=True)
    
    __table_args__ = (
        UniqueConstraint('route_id', 'stop_id', name='uq_route_stop'),
        UniqueConstraint('route_id', 'sequence', name='uq_route_sequence'),
    )
    
    route = relationship("Route", back_populates="route_stops")
    stop = relationship("Stop", back_populates="route_stops")
