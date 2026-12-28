import logging
from datetime import UTC, datetime

import httpx

from src.domain.ports import FetchedPageData, FetchedPostData, SocialUserProfile
from src.domain.value_objects import SocialPlatform

logger = logging.getLogger("pulseboard.infrastructure.social.meta")

REACH_METRICS_FALLBACK = ("page_total_media_view_unique", "page_impressions_unique")
ENGAGEMENT_METRICS_FALLBACK = ("page_post_engagements", "page_engaged_users")


class MetaGraphGateway:
    """Facebook Graph API adapter with ordered fallback for deprecated metrics."""

    def __init__(
        self,
        *,
        app_id: str = "",
        app_secret: str = "",
        api_version: str = "v25.0",
        client: httpx.Client | None = None,
    ) -> None:
        self._app_id = app_id
        self._app_secret = app_secret
        self._api_version = api_version
        self._base_url = f"https://graph.facebook.com/{api_version}"
        self._external_client = client

    def _get(self, path: str, params: dict[str, str | int]) -> httpx.Response:
        if self._external_client is not None:
            return self._external_client.get(f"{self._base_url}{path}", params=params, timeout=10.0)
        with httpx.Client(timeout=10.0) as client:
            return client.get(f"{self._base_url}{path}", params=params)

    def verify_user_token(self, access_token: str) -> SocialUserProfile | None:
        if not access_token:
            return None
        try:
            response = self._get(
                "/me",
                {"fields": "id,name,email", "access_token": access_token},
            )
            if response.status_code != 200:
                logger.warning(
                    "Meta token verification failed with status %s", response.status_code
                )
                return None
            data = response.json()
            return SocialUserProfile(
                external_id=str(data["id"]),
                name=str(data.get("name") or "Facebook User"),
                email=data.get("email"),
                access_token=access_token,
            )
        except Exception as exc:
            logger.error("Error verifying Meta token: %s", type(exc).__name__)
            return None

    def exchange_long_lived_token(self, short_lived_token: str) -> str:
        if not self._app_id or not self._app_secret:
            return short_lived_token
        try:
            response = self._get(
                "/oauth/access_token",
                {
                    "grant_type": "fb_exchange_token",
                    "client_id": self._app_id,
                    "client_secret": self._app_secret,
                    "fb_exchange_token": short_lived_token,
                },
            )
            if response.status_code == 200:
                return str(response.json().get("access_token", short_lived_token))
            return short_lived_token
        except Exception:
            return short_lived_token

    def _fetch_insight_with_fallback(
        self,
        fb_page_id: str,
        page_token: str,
        metrics: tuple[str, ...],
        period: str = "days_28",
    ) -> int:
        for metric in metrics:
            try:
                response = self._get(
                    f"/{fb_page_id}/insights/{metric}",
                    {"period": period, "access_token": page_token},
                )
                if response.status_code == 200:
                    data_list = response.json().get("data", [])
                    if data_list and data_list[0].get("values"):
                        value = data_list[0]["values"][-1].get("value", 0)
                        return int(value or 0)
                logger.info(
                    "Meta insight '%s' unavailable (status %s), trying fallback",
                    metric,
                    response.status_code,
                )
            except Exception as exc:
                logger.warning("Meta insight '%s' failed: %s", metric, type(exc).__name__)
        return 0

    def _parse_created_time(self, raw_value: str | None) -> datetime | None:
        if not raw_value:
            return None
        try:
            normalized = raw_value.replace("+0000", "+00:00")
            parsed = datetime.fromisoformat(normalized)
            return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed.astimezone(UTC)
        except ValueError:
            return None

    def fetch_pages_and_posts(
        self,
        access_token: str | None = None,
        *,
        days: int = 28,
    ) -> list[FetchedPageData]:
        if not access_token:
            return []

        response = self._get(
            "/me/accounts",
            {"fields": "id,name,access_token,category", "access_token": access_token},
        )
        if response.status_code != 200:
            logger.warning("Meta /me/accounts returned status %s", response.status_code)
            return []

        pages: list[FetchedPageData] = []
        for raw_page in response.json().get("data", []):
            fb_page_id = str(raw_page["id"])
            page_token = str(raw_page.get("access_token") or "")
            if not page_token:
                continue

            details_resp = self._get(
                f"/{fb_page_id}",
                {"fields": "followers_count,fan_count,name", "access_token": page_token},
            )
            details = details_resp.json() if details_resp.status_code == 200 else {}
            followers = int(details.get("followers_count") or details.get("fan_count") or 0)
            page_name = str(details.get("name") or raw_page.get("name") or fb_page_id)

            reach = self._fetch_insight_with_fallback(
                fb_page_id,
                page_token,
                REACH_METRICS_FALLBACK,
            )
            engagement = self._fetch_insight_with_fallback(
                fb_page_id,
                page_token,
                ENGAGEMENT_METRICS_FALLBACK,
            )

            posts_resp = self._get(
                f"/{fb_page_id}/posts",
                {
                    "fields": (
                        "id,message,created_time,is_published,full_picture,"
                        "reactions.summary(total_count).limit(0),"
                        "comments.summary(total_count).limit(0),"
                        "shares"
                    ),
                    "limit": 10,
                    "access_token": page_token,
                },
            )
            raw_posts = posts_resp.json().get("data", []) if posts_resp.status_code == 200 else []

            posts = [
                FetchedPostData(
                    external_post_id=str(item["id"]),
                    message=item.get("message"),
                    created_time=self._parse_created_time(item.get("created_time")),
                    is_published=bool(item.get("is_published", True)),
                    full_picture=item.get("full_picture"),
                    reactions_count=int(
                        item.get("reactions", {}).get("summary", {}).get("total_count", 0)
                    ),
                    comments_count=int(
                        item.get("comments", {}).get("summary", {}).get("total_count", 0)
                    ),
                    shares_count=int(item.get("shares", {}).get("count", 0)),
                )
                for item in raw_posts
                if item.get("id")
            ]

            pages.append(
                FetchedPageData(
                    platform=SocialPlatform.FACEBOOK,
                    external_page_id=fb_page_id,
                    name=page_name,
                    category=raw_page.get("category"),
                    access_token=page_token,
                    followers=followers,
                    reach=reach,
                    engagement=engagement,
                    posts=posts,
                )
            )
        return pages
