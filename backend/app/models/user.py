import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, JSON, Uuid
from sqlalchemy.orm import relationship
from ..core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=True)
    email = Column(String(255), unique=True, nullable=True)
    phone = Column(String(20), unique=True, nullable=True)
    password_hash = Column(String(255), nullable=True)
    role = Column(String(40), default="passenger", nullable=False, index=True)
    device_id = Column(String(120), nullable=True)
    operator_id = Column(Uuid(as_uuid=True), nullable=True)
    institution_id = Column(Uuid(as_uuid=True), nullable=True)
    language = Column(String(10), default="en")
    preferences = Column(JSON, default=dict)
    consent_flags = Column(JSON, default=dict)
    is_guest = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    journeys = relationship("Journey", back_populates="user")
    favorites = relationship("Favorite", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    incident_reports = relationship("IncidentReport", back_populates="user")
