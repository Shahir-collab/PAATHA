import uuid
from datetime import datetime
from sqlalchemy import Column, Date, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base
from .enums import TripStatusEnum, DataSourceEnum

class Trip(Base):
    __tablename__ = 'trips'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    service_id = Column(UUID(as_uuid=True), ForeignKey('services.id'))
    route_id = Column(UUID(as_uuid=True), ForeignKey('routes.id'), nullable=True)
    service_date = Column(Date)
    scheduled_departure = Column(DateTime)
    scheduled_arrival = Column(DateTime, nullable=True)
    actual_departure = Column(DateTime, nullable=True)
    actual_arrival = Column(DateTime, nullable=True)
    status = Column(Enum(TripStatusEnum), default=TripStatusEnum.SCHEDULED)
    data_source = Column(Enum(DataSourceEnum), default=DataSourceEnum.DEMO)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    service = relationship("Service", back_populates="trips")
    route = relationship("Route", back_populates="trips")
    stop_times = relationship("StopTime", back_populates="trip")
    virtual_buses = relationship("VirtualBus", back_populates="trip")
    journeys = relationship("Journey", back_populates="trip")
