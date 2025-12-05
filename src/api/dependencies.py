from fastapi import Depends
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user_dep, AuthUser
from infrastructure.db.repositories import ReportRepository
from application.use_cases import (
    CreateReportUseCase,
    GetReportUseCase,
    ListReportsByRideUseCase,
    ListReportsByUserUseCase,
    ChangeReportStatusUseCase,
)


def get_db_dep():
    return next(get_db())


def get_report_repo(db: Session = Depends(get_db)) -> ReportRepository:
    return ReportRepository(db)


def get_create_report_uc(repo=Depends(get_report_repo)) -> CreateReportUseCase:
    return CreateReportUseCase(repo=repo)


def get_get_report_uc(repo=Depends(get_report_repo)) -> GetReportUseCase:
    return GetReportUseCase(repo=repo)


def get_list_reports_by_ride_uc(repo=Depends(get_report_repo)) -> ListReportsByRideUseCase:
    return ListReportsByRideUseCase(repo=repo)


def get_list_reports_by_user_uc(repo=Depends(get_report_repo)) -> ListReportsByUserUseCase:
    return ListReportsByUserUseCase(repo=repo)


def get_change_report_status_uc(repo=Depends(get_report_repo)) -> ChangeReportStatusUseCase:
    return ChangeReportStatusUseCase(repo=repo)


def get_current_user() -> AuthUser:
    return Depends(get_current_user_dep)
