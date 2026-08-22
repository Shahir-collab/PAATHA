from pydantic import BaseModel
from typing import List, Any, Optional

class NearbyRequest(BaseModel):
    latitude: float
    longitude: float
    radius_km: float = 5.0
    limit: int = 20
    
class SearchRequest(BaseModel):
    query: str
    type_filter: Optional[str] = None
    
class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    page_size: int
    
class HealthResponse(BaseModel):
    status: str
    database: str
    redis: str
    version: str
    
class StatsResponse(BaseModel):
    districts: List[dict]
    totals: dict
