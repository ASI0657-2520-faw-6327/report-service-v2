from uuid import UUID
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status

from api.schemas import ReportCreate, ReportRead
from core.security import AuthUser, get_current_user_dep
from application.use_cases import (
    CreateReportUseCase,
    GetReportUseCase,
    ListReportsByRideUseCase,
    ListReportsByUserUseCase,
    ChangeReportStatusUseCase,
)
from domain.enums import ReportStatus
from api.dependencies import (
    get_create_report_uc,
    get_get_report_uc,
    get_list_reports_by_ride_uc,
    get_list_reports_by_user_uc,
    get_change_report_status_uc,
)

from pydantic import BaseModel

class ChangeStatusBody(BaseModel):
    status: ReportStatus




router = APIRouter(prefix="/reports", tags=["reports"])


@router.post(
    "",
    response_model=ReportRead,
    status_code=status.HTTP_201_CREATED,
)
def create_report(
    data: ReportCreate,
    current_user: AuthUser = Depends(get_current_user_dep),
    uc: CreateReportUseCase = Depends(get_create_report_uc),
):
    # reporter_id viene del JWT
    report = uc.execute(
        reporter_id=current_user.user_id,
        target_type=data.target_type,
        ride_id=data.ride_id,
        reported_user_id=data.reported_user_id,
        reason=data.reason,
        description=data.description,
    )
    return report


@router.get("/{report_id}", response_model=ReportRead)
def get_report(
    report_id: UUID,
    current_user: AuthUser = Depends(get_current_user_dep),
    uc: GetReportUseCase = Depends(get_get_report_uc),
):
    report = uc.execute(report_id)
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    # Aquí podrías meter lógica de autorización (roles, etc.)
    return report


@router.get("/ride/{ride_id}", response_model=List[ReportRead])
def list_reports_for_ride(
    ride_id: int,
    current_user: AuthUser = Depends(get_current_user_dep),
    uc: ListReportsByRideUseCase = Depends(get_list_reports_by_ride_uc),
):
    reports = list(uc.execute(ride_id))
    return reports


@router.get("/user/{user_id}", response_model=List[ReportRead])
def list_reports_for_user(
    user_id: str,
    current_user: AuthUser = Depends(get_current_user_dep),
    uc: ListReportsByUserUseCase = Depends(get_list_reports_by_user_uc),
):
    # Otra vez, aquí podrías agregar lógica para limitar quién puede ver qué
    reports = list(uc.execute(user_id))
    return reports


@router.patch("/{report_id}/status", response_model=ReportRead)
def change_report_status(
    report_id: UUID,
    body: ChangeStatusBody,
    current_user: AuthUser = Depends(get_current_user_dep),
    uc: ChangeReportStatusUseCase = Depends(get_change_report_status_uc),
):
    # Aquí típicamente exigirías que el usuario tenga rol de admin/moderador
    if not current_user.roles or "ADMIN" not in current_user.roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    report = uc.execute(report_id, body.status)
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    return report
