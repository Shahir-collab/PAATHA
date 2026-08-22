from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from ..models.enums import IncidentTypeEnum

class ReportRequest(BaseModel):
    incident_type: IncidentTypeEnum
    latitude: float
    longitude: float
    description: Optional[str] = None
    virtual_bus_id: Optional[UUID] = None
    
class ReportResponse(BaseModel):
    id: UUID
    incident_type: IncidentTypeEnum
    confidence: float
    created_at: datetime
