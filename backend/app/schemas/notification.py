from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID
from ..models.enums import NotificationTypeEnum

class NotificationResponse(BaseModel):
    id: UUID
    type: NotificationTypeEnum
    title: str
    body: str
    data: Optional[Dict[str, Any]]
    sent_at: datetime
    read: bool
