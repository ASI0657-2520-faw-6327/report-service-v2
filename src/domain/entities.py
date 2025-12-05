from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from .enums import ReportTargetType, ReportStatus


@dataclass
class Report:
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
