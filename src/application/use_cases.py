from datetime import datetime
from uuid import uuid4, UUID
from typing import Iterable

from domain.entities import Report
from domain.enums import ReportTargetType, ReportStatus
from application.repositories import ReportRepositoryPort


class CreateReportUseCase:
    def __init__(self, repo: ReportRepositoryPort):
        self.repo = repo

    def execute(
        self,
        *,
        reporter_id: str,
        target_type: ReportTargetType,
        ride_id: int | None,
        reported_user_id: str | None,
        reason: str,
        description: str | None,
    ) -> Report:
        now = datetime.utcnow()
        report = Report(
            id=uuid4(),
            reporter_id=reporter_id,
            target_type=target_type,
            ride_id=ride_id if target_type == ReportTargetType.RIDE else None,
            reported_user_id=reported_user_id if target_type == ReportTargetType.USER else None,
            reason=reason,
            description=description,
            status=ReportStatus.PENDING,
            created_at=now,
            updated_at=now,
        )
        return self.repo.create(report)


class GetReportUseCase:
    def __init__(self, repo: ReportRepositoryPort):
        self.repo = repo

    def execute(self, report_id: UUID) -> Report | None:
        return self.repo.get_by_id(report_id)


class ListReportsByRideUseCase:
    def __init__(self, repo: ReportRepositoryPort):
        self.repo = repo

    def execute(self, ride_id: int) -> Iterable[Report]:
        return self.repo.list_by_ride(ride_id)


class ListReportsByUserUseCase:
    def __init__(self, repo: ReportRepositoryPort):
        self.repo = repo

    def execute(self, user_id: str) -> Iterable[Report]:
        return self.repo.list_by_user(user_id)


class ChangeReportStatusUseCase:
    def __init__(self, repo: ReportRepositoryPort):
        self.repo = repo

    def execute(self, report_id: UUID, status: ReportStatus) -> Report | None:
        return self.repo.change_status(report_id, status)
