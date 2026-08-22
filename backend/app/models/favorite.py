import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..core.database import Base

class Favorite(Base):
    __tablename__ = 'favorites'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    stop_id = Column(UUID(as_uuid=True), ForeignKey('stops.id'), nullable=True)
    route_id = Column(UUID(as_uuid=True), ForeignKey('routes.id'), nullable=True)
    service_id = Column(UUID(as_uuid=True), ForeignKey('services.id'), nullable=True)
    label = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint('user_id', 'stop_id', 'route_id', 'service_id', name='uq_user_favorite'),
    )
    
    user = relationship("User", back_populates="favorites")
    stop = relationship("Stop", back_populates="favorites")
    route = relationship("Route", back_populates="favorites")
    service = relationship("Service", back_populates="favorites")
