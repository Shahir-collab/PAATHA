from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from .stop import StopBrief
from .route import RouteBrief

class FavoriteRequest(BaseModel):
    stop_id: Optional[UUID] = None
    route_id: Optional[UUID] = None
    service_id: Optional[UUID] = None
    label: Optional[str] = None
    
class FavoriteResponse(BaseModel):
    id: UUID
    label: Optional[str]
    stop: Optional[StopBrief] = None
    route: Optional[RouteBrief] = None
    service_name: Optional[str] = None
