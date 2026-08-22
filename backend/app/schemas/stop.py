from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
from ..models.enums import BusTypeEnum, ConfidenceLevelEnum, DataSourceEnum

class StopBrief(BaseModel):
    id: UUID
    name: str
    latitude: float
    longitude: float
    
class UpcomingBus(BaseModel):
    bus_id: UUID
    service_name: str
    bus_type: BusTypeEnum
    destination: str
    eta_minutes: int
    confidence_level: ConfidenceLevelEnum
    data_source: DataSourceEnum
    distance_km: float
    
class StopResponse(StopBrief):
    name_ml: Optional[str]
    district: Optional[str]
    landmark: Optional[str]
    upcoming_buses: List[UpcomingBus]
