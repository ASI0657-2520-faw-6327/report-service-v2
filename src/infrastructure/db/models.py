from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, String, Enum, DateTime, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from domain.enums import ReportTargetType, ReportStatus
from .base import Base


class ReportModel(Base):
    __tablename__ = "reports"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    reporter_id = Column(String, nullable=False)

    target_type = Column(Enum(ReportTargetType, name="report_target_type"), nullable=False)

    ride_id = Column(Integer, nullable=True)
    reported_user_id = Column(String, nullable=True)

    reason = Column(String, nullable=False)
    description = Column(String, nullable=True)

    status = Column(Enum(ReportStatus, name="report_status"), nullable=False, default=ReportStatus.PENDING)

    created_at = Column(DateTime(timezone=False), nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=False), nullable=False, default=datetime.utcnow)
