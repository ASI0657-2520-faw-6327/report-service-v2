from typing import Iterable
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select

from domain.entities import Report
from domain.enums import ReportTargetType, ReportStatus
from application.repositories import ReportRepositoryPort
from .models import ReportModel


def _to_entity(model: ReportModel) -> Report:
    return Report(
        id=model.id,
        reporter_id=model.reporter_id,
        target_type=model.target_type,
        ride_id=model.ride_id,
        reported_user_id=model.reported_user_id,
        reason=model.reason,
        description=model.description,
        status=model.status,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class ReportRepository(ReportRepositoryPort):
    def __init__(self, db: Session):
        self.db = db

    def create(self, report: Report) -> Report:
        model = ReportModel(
            id=report.id,
            reporter_id=report.reporter_id,
            target_type=report.target_type,
            ride_id=report.ride_id,
            reported_user_id=report.reported_user_id,
            reason=report.reason,
            description=report.description,
            status=report.status,
            created_at=report.created_at,
            updated_at=report.updated_at,
        )
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return _to_entity(model)

    def get_by_id(self, report_id: UUID) -> Report | None:
        stmt = select(ReportModel).where(ReportModel.id == report_id)
        result = self.db.execute(stmt).scalar_one_or_none()
        if result is None:
            return None
        return _to_entity(result)

    def list_by_ride(self, ride_id: int) -> Iterable[Report]:
        stmt = select(ReportModel).where(
            ReportModel.target_type == ReportTargetType.RIDE,
            ReportModel.ride_id == ride_id,
        )
        results = self.db.execute(stmt).scalars().all()
        return [_to_entity(m) for m in results]

    def list_by_user(self, user_id: str) -> Iterable[Report]:
        stmt = select(ReportModel).where(
            ReportModel.target_type == ReportTargetType.USER,
            ReportModel.reported_user_id == user_id,
        )
        results = self.db.execute(stmt).scalars().all()
        return [_to_entity(m) for m in results]

    def change_status(self, report_id: UUID, status: ReportStatus) -> Report | None:
        stmt = select(ReportModel).where(ReportModel.id == report_id)
        model = self.db.execute(stmt).scalar_one_or_none()
        if model is None:
            return None

        model.status = status
        from datetime import datetime

        model.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(model)
        return _to_entity(model)
