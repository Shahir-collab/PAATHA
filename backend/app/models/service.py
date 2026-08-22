import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Enum, ForeignKey, Time
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base
from .enums import BusTypeEnum, DataSourceEnum

class Service(Base):
    __tablename__ = 'services'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    service_name = Column(String(200))
    bus_type = Column(Enum(BusTypeEnum))
    bus_type_original = Column(String(100), nullable=True)
    origin = Column(String(200))
    destination = Column(String(200))
    via_text = Column(String(500), nullable=True)
    depot_id = Column(UUID(as_uuid=True), ForeignKey('depots.id'), nullable=True)
    departure_time = Column(Time)
    scheduled_arrival = Column(Time, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    reservation_available = Column(Boolean, default=False)
    is_return = Column(Boolean, default=False)
    active = Column(Boolean, default=True)
    data_source = Column(Enum(DataSourceEnum), default=DataSourceEnum.DEMO)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    depot = relationship("Depot", back_populates="services")
    trips = relationship("Trip", back_populates="service")
    virtual_buses = relationship("VirtualBus", back_populates="service")
    favorites = relationship("Favorite", back_populates="service")
