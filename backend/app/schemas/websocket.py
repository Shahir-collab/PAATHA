from pydantic import BaseModel
from typing import Optional, Dict, Any, Literal
from uuid import UUID
from ..models.enums import BusStateEnum, ConfidenceLevelEnum, IncidentTypeEnum
from .stop import StopBrief

class WSMessage(BaseModel):
    type: str
    data: Dict[str, Any]
    timestamp: int
    
class BusLocationUpdate(BaseModel):
    type: Literal["BUS_LOCATION_UPDATE"] = "BUS_LOCATION_UPDATE"
    bus_id: UUID
    lat: float
    lon: float
    speed: float
    heading: float
    confidence: float
    confidence_level: ConfidenceLevelEnum
    contributors: int
    state: BusStateEnum
    next_stop: Optional[StopBrief]
    timestamp: int
    
class BusStateUpdate(BaseModel):
    type: Literal["BUS_STATE_UPDATE"] = "BUS_STATE_UPDATE"
    bus_id: UUID
    old_state: BusStateEnum
    new_state: BusStateEnum
    stop_id: Optional[UUID] = None
    timestamp: int
    
class StopEvent(BaseModel):
    type: Literal["STOP_ARRIVAL", "STOP_DEPARTURE"]
    bus_id: UUID
    stop_id: UUID
    stop_name: str
    timestamp: int
    
class TrafficUpdate(BaseModel):
    type: Literal["TRAFFIC_UPDATE"] = "TRAFFIC_UPDATE"
    road_segment: str
    status: str
    delay_minutes: int
    timestamp: int
    
class IncidentUpdate(BaseModel):
    type: Literal["INCIDENT_UPDATE"] = "INCIDENT_UPDATE"
    bus_id: UUID
    incident_type: IncidentTypeEnum
    confidence: float
    latitude: float
    longitude: float
    timestamp: int
