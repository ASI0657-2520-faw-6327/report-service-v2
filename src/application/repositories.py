from typing import Protocol, Iterable
from uuid import UUID

from domain.entities import Report
from domain.enums import ReportTargetType, ReportStatus


class ReportRepositoryPort(Protocol):
    def create(self, report: Report) -> Report:
        ...

    def get_by_id(self, report_id: UUID) -> Report | None:
        ...

    def list_by_ride(self, ride_id: int) -> Iterable[Report]:
        ...

    def list_by_user(self, user_id: str) -> Iterable[Report]:
        ...

    def change_status(self, report_id: UUID, status: ReportStatus) -> Report | None:
        ...
