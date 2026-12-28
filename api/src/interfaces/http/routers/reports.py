from fastapi import APIRouter, HTTPException, status

from src.application.dto import (
    AIReportDTO,
    ForbiddenPageAccessError,
    MissingAPIKeyError,
    PageNotFoundError,
)
from src.application.use_cases import GenerateAIReportUseCase
from src.interfaces.http.dependencies import AIConfigDep, ContainerDep, CurrentUserDep
from src.interfaces.http.schemas import AIReportResponse

router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


def _to_response(dto: AIReportDTO) -> AIReportResponse:
    return AIReportResponse(
        id=dto.id,
        page_id=dto.page_id,
        provider=dto.provider,
        executive_summary=dto.executive_summary,
        key_findings=dto.key_findings,
        recommendations=dto.recommendations,
        created_at=dto.created_at,
    )


@router.post("/{page_id}", response_model=AIReportResponse)
def generate_report(
    page_id: int,
    ai_config: AIConfigDep,
    current_user: CurrentUserDep,
    container: ContainerDep,
) -> AIReportResponse:
    """Generate a strategic AI report (accepts optional BYOK headers, never persisted)."""
    if current_user.id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user")
    use_case = GenerateAIReportUseCase(
        uow=container.uow(),
        gateways=container.ai_gateways,
    )
    try:
        report = use_case.execute(current_user.id, page_id, ai_config)
    except PageNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ForbiddenPageAccessError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except MissingAPIKeyError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _to_response(report)


@router.get("/{page_id}", response_model=list[AIReportResponse])
def list_reports(
    page_id: int,
    current_user: CurrentUserDep,
    container: ContainerDep,
) -> list[AIReportResponse]:
    if current_user.id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user")
    use_case = GenerateAIReportUseCase(
        uow=container.uow(),
        gateways=container.ai_gateways,
    )
    try:
        reports = use_case.list_reports(current_user.id, page_id)
    except PageNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ForbiddenPageAccessError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    return [_to_response(r) for r in reports]
