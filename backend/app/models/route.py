import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON, Uuid, ForeignKey
from sqlalchemy.orm import relationship
from ..core.database import Base


class Route(Base):
    __tablename__ = "routes"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(300), index=True)
    short_name = Column(String(80), nullable=True)
    mode = Column(String(40), default="bus", index=True)  # bus | metro | rail | ferry | shuttle
    operator_id = Column(Uuid(as_uuid=True), ForeignKey("operators.id"), nullable=True)
    gtfs_route_id = Column(String(120), nullable=True, index=True)
    origin = Column(String(200), index=True)
    destination = Column(String(200), index=True)
    via_text = Column(String(500), nullable=True)
    geometry = Column(JSON, nullable=True)
    distance_km = Column(Float, nullable=True)
    base_fare_inr = Column(Float, nullable=True)
    source = Column(String(80), default="PAATHA")
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    route_stops = relationship("RouteStop", back_populates="route")
    trips = relationship("Trip", back_populates="route")
    virtual_buses = relationship("VirtualBus", back_populates="route")
    favorites = relationship("Favorite", back_populates="route")


from .route_stop import RouteStop
