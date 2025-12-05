from datetime import datetime
from uuid import UUID
from pydantic import BaseModel

from domain.enums import ReportTargetType, ReportStatus


class ReportBase(BaseModel):
    target_type: ReportTargetType
    ride_id: int | None = None
    reported_user_id: str | None = None
    reason: str
    description: str | None = None


class ReportCreate(ReportBase):
    pass


class ReportRead(BaseModel):
    id: UUID
    reporter_id: str
    target_type: ReportTargetType
    ride_id: int | None
    reported_user_id: str | None
    reason: str
    description: str | None
    status: ReportStatus
    created_at: datetime
    updated_at: datetime
    
    
    model_config = {
        "from_attributes": True
    }
