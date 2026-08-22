from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from ..models.enums import MotionStateEnum, JourneyStatusEnum
from .stop import StopBrief

class JourneyStartRequest(BaseModel):
    session_id: str
    origin_stop_id: Optional[UUID] = None
    destination_stop_id: Optional[UUID] = None
    
class JourneyStartResponse(BaseModel):
    journey_id: UUID
    session_id: str
    status: JourneyStatusEnum
    
class TelemetryRequest(BaseModel):
    latitude: float
    longitude: float
    speed: Optional[float] = None
    heading: Optional[float] = None
    accuracy: Optional[float] = None
    motion_state: Optional[MotionStateEnum] = None
    battery_level: Optional[float] = None
    timestamp: datetime
    
class TelemetryBatchRequest(BaseModel):
    points: List[TelemetryRequest]
    
class JourneyEndRequest(BaseModel):
    reason: Optional[str] = None
    
class JourneyResponse(BaseModel):
    id: UUID
    session_id: str
    status: JourneyStatusEnum
    started_at: datetime
    ended_at: Optional[datetime] = None
    detected_bus: Optional[dict] = None  # Using dict for BusBrief to avoid circular imports
    confidence: float
    origin_stop: Optional[StopBrief] = None
    destination_stop: Optional[StopBrief] = None

JourneyStart = JourneyStartRequest
TelemetrySubmit = TelemetryRequest
JourneyEnd = JourneyEndRequest

