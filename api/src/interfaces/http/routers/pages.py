from fastapi import APIRouter, HTTPException, status

from src.application.dto import ForbiddenPageAccessError, PageNotFoundError
from src.application.use_cases import (
    GetPageDashboardUseCase,
    SyncPagesUseCase,
    to_page_summary,
)
from src.interfaces.http.dependencies import ContainerDep, CurrentUserDep
from src.interfaces.http.schemas import (
    AlertResponse,
    DashboardResponse,
    PageSummaryResponse,
    PostResponse,
    SyncPagesRequest,
    SyncPagesResponse,
)

router = APIRouter(prefix="/api/v1/pages", tags=["pages"])


def _to_page_response(p) -> PageSummaryResponse:
    return PageSummaryResponse(
        id=p.id,
        platform=p.platform,
        external_page_id=p.external_page_id,
        name=p.name,
        category=p.category,
        followers=p.followers,
        followers_change=p.followers_change,
        reach=p.reach,
        reach_change=p.reach_change,
        engagement=p.engagement,
        engagement_change=p.engagement_change,
        new_posts_count=p.new_posts_count,
        new_posts_change=p.new_posts_change,
        last_sync_at=p.last_sync_at,
    )


@router.get("", response_model=list[PageSummaryResponse])
def list_pages(
    current_user: CurrentUserDep,
    container: ContainerDep,
) -> list[PageSummaryResponse]:
    if current_user.id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user")
    with container.uow() as uow:
        pages = uow.pages.list_by_user(current_user.id)
    return [_to_page_response(to_page_summary(p)) for p in pages]


@router.post("/sync", response_model=SyncPagesResponse)
def sync_pages(
    current_user: CurrentUserDep,
    container: ContainerDep,
    payload: SyncPagesRequest | None = None,
) -> SyncPagesResponse:
    if current_user.id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user")
    req = payload or SyncPagesRequest()
    use_case = SyncPagesUseCase(
        uow=container.uow(),
        social_gateway=container.social_gateway,
        evaluator=container.evaluator,
    )
    result = use_case.execute(
        current_user.id,
        access_token=req.access_token,
        days=req.days,
    )
    return SyncPagesResponse(
        synced_pages=result.synced_pages,
        synced_posts=result.synced_posts,
        alerts_generated=result.alerts_generated,
        pages=[
            PageSummaryResponse(
                id=p.id,
                platform=p.platform,
                external_page_id=p.external_page_id,
                name=p.name,
                category=p.category,
                followers=p.followers,
                followers_change=p.followers_change,
                reach=p.reach,
                reach_change=p.reach_change,
                engagement=p.engagement,
                engagement_change=p.engagement_change,
                new_posts_count=p.new_posts_count,
                new_posts_change=p.new_posts_change,
                last_sync_at=p.last_sync_at,
            )
            for p in result.pages
        ],
    )


@router.get("/{page_id}/dashboard", response_model=DashboardResponse)
def get_page_dashboard(
    page_id: int,
    current_user: CurrentUserDep,
    container: ContainerDep,
) -> DashboardResponse:
    if current_user.id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user")
    use_case = GetPageDashboardUseCase(
        uow=container.uow(),
        evaluator=container.evaluator,
    )
    try:
        dashboard = use_case.execute(current_user.id, page_id)
    except PageNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ForbiddenPageAccessError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc

    p = dashboard.page
    return DashboardResponse(
        page=PageSummaryResponse(
            id=p.id,
            platform=p.platform,
            external_page_id=p.external_page_id,
            name=p.name,
            category=p.category,
            followers=p.followers,
            followers_change=p.followers_change,
            reach=p.reach,
            reach_change=p.reach_change,
            engagement=p.engagement,
            engagement_change=p.engagement_change,
            new_posts_count=p.new_posts_count,
            new_posts_change=p.new_posts_change,
            last_sync_at=p.last_sync_at,
        ),
        alerts=[
            AlertResponse(
                id=a.id,
                code=a.code,
                type=a.type,
                title=a.title,
                message=a.message,
                metric=a.metric,
            )
            for a in dashboard.alerts
        ],
        posts=[
            PostResponse(
                id=post.id,
                external_post_id=post.external_post_id,
                message=post.message,
                created_time=post.created_time,
                is_published=post.is_published,
                full_picture=post.full_picture,
                reactions_count=post.reactions_count,
                comments_count=post.comments_count,
                shares_count=post.shares_count,
                total_interactions=post.total_interactions,
                rating_label=post.rating_label,
                rating_status=post.rating_status,
                ai_observations=post.ai_observations,
            )
            for post in dashboard.posts
        ],
    )
