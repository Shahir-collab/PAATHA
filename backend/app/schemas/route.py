from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from uuid import UUID
from .stop import StopBrief

class RouteStopSequence(StopBrief):
    sequence: int
    
class RouteBrief(BaseModel):
    id: UUID
    name: str
    origin: str
    destination: str
    
class RouteResponse(RouteBrief):
    via_text: Optional[str]
    distance_km: Optional[float]
    stops: List[RouteStopSequence]
    geometry: Optional[Dict[str, Any]]
