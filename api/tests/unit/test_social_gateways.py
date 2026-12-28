import httpx

from src.domain.value_objects import SocialPlatform
from src.infrastructure.social import DemoSocialGateway, MetaGraphGateway


def test_demo_gateway_returns_two_realistic_pages() -> None:
    gateway = DemoSocialGateway()
    pages = gateway.fetch_pages_and_posts(days=28)
    assert len(pages) == 2
    names = {p.name for p in pages}
    assert "Pulse Coffee Roasters" in names
    assert "Aura Fitness Studio" in names
    assert all(p.platform == SocialPlatform.FACEBOOK for p in pages)
    assert all(len(p.posts) >= 4 for p in pages)


def test_meta_graph_gateway_fallback_for_deprecated_metrics() -> None:
    requested_paths: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        requested_paths.append(path)
        if path.endswith("/me/accounts"):
            return httpx.Response(
                200,
                json={
                    "data": [
                        {
                            "id": "123",
                            "name": "Test Page",
                            "category": "Retail",
                            "access_token": "page-tok-123",
                        }
                    ]
                },
            )
        if path.endswith("/123"):
            return httpx.Response(200, json={"followers_count": 2500, "name": "Test Page"})
        if path.endswith("/123/insights/page_total_media_view_unique"):
            return httpx.Response(400, json={"error": {"message": "deprecated"}})
        if path.endswith("/123/insights/page_impressions_unique"):
            return httpx.Response(200, json={"data": [{"values": [{"value": 9800}]}]})
        if path.endswith("/123/insights/page_post_engagements"):
            return httpx.Response(400, json={"error": {"message": "deprecated"}})
        if path.endswith("/123/insights/page_engaged_users"):
            return httpx.Response(200, json={"data": [{"values": [{"value": 420}]}]})
        if path.endswith("/123/posts"):
            return httpx.Response(
                200,
                json={
                    "data": [
                        {
                            "id": "123_1",
                            "message": "Lanzamiento de producto",
                            "created_time": "2026-12-20T12:00:00+0000",
                            "is_published": True,
                            "reactions": {"summary": {"total_count": 30}},
                            "comments": {"summary": {"total_count": 5}},
                            "shares": {"count": 4},
                        }
                    ]
                },
            )
        return httpx.Response(404)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    gateway = MetaGraphGateway(client=client)
    pages = gateway.fetch_pages_and_posts(access_token="user-tok")

    assert len(pages) == 1
    page = pages[0]
    assert page.followers == 2500
    assert page.reach == 9800
    assert page.engagement == 420
    assert len(page.posts) == 1
    assert page.posts[0].reactions_count == 30
    assert any("page_total_media_view_unique" in p for p in requested_paths)
    assert any("page_impressions_unique" in p for p in requested_paths)
    assert any("page_post_engagements" in p for p in requested_paths)
    assert any("page_engaged_users" in p for p in requested_paths)
