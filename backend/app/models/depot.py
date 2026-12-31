import uuid
from datetime import datetime
from sqlalchemy import Uuid, Column, String, Float, DateTime
from sqlalchemy.orm import relationship
from ..core.database import Base

class Depot(Base):
    __tablename__ = 'depots'
    
    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200))
    district = Column(String(100))
    phone = Column(String(50), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    services = relationship("Service", back_populates="depot")
