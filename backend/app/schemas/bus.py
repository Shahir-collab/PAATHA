from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from ..models.enums import BusTypeEnum, BusStateEnum, ConfidenceLevelEnum, DataSourceEnum
from .stop import StopBrief

class BusBrief(BaseModel):
    id: UUID
    display_id: str
    bus_type: BusTypeEnum
    service_name: str
    destination: str
    latitude: float
    longitude: float
    speed: float
    confidence_level: ConfidenceLevelEnum
    state: BusStateEnum
    data_source: DataSourceEnum
    last_updated: datetime
    
class BusResponse(BusBrief):
    origin: str
    via_text: Optional[str]
    heading: float
    next_stop: Optional[StopBrief]
    previous_stop: Optional[StopBrief]
    confidence: float
    contributor_count: int
    estimated_delay_minutes: int
    route_progress: Optional[float]
    
class BusListResponse(BaseModel):
    buses: List[BusResponse]
    total: int
    live_count: int
    
class BusHistoryEntry(BaseModel):
    latitude: float
    longitude: float
    speed: float
    heading: float
    state: BusStateEnum
    timestamp: datetime

BusServiceResponse = BusResponse
VirtualBusResponse = BusResponse
BusHistoryResponse = BusHistoryEntry

