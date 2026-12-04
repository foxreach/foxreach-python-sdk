from __future__ import annotations

from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


def _cat(category: Any) -> Any:
    return ",".join(category) if isinstance(category, (list, tuple)) else category


def _dict(result: Any) -> Any:
    return result if isinstance(result, dict) else {}


def _params(page: Any, page_size: Any, unread: Any, category: Any = None) -> dict:
    if isinstance(category, (list, tuple)):
        category = ",".join(category)
    return {
        k: v for k, v in {"page": page, "pageSize": page_size, "unread": unread, "category": category}.items()
        if v is not None
    }


class NotificationsResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(self, *, page: Any = None, page_size: Any = None, unread: Any = None, category: Any = None) -> Any:
        """One page of the key creator's notifications, newest first. category is replies, campaigns, inboxes, imports, billing, workspace, setup or setup (a comma-separated string or a list). Check meta.hasMore for another page. Requires read scope."""
        return _dict(self._http.request("GET", "/notifications", params=_params(page, page_size, unread, category)))

    def category_counts(self, *, unread: Any = None) -> Any:
        """How many notifications sit in each category (the numbers on the filter pills). Pass unread=True to count only unread ones. Requires read scope."""
        return _dict(self._http.request("GET", "/notifications/category-counts", params=_params(None, None, unread)))

    def unread_count(self) -> Any:
        """How many notifications are not read yet. Requires read scope."""
        return _dict(self._http.request("GET", "/notifications/unread-count"))

    def mark_read(self, notification_id: str) -> Any:
        """Mark one notification as read. Idempotent. Requires write scope."""
        return _dict(self._http.request("POST", f"/notifications/{notification_id}/read"))

    def mark_all_read(self, *, category: Any = None) -> Any:
        """Mark every unread notification as read. Pass category (a comma-separated string or a list of replies, campaigns, inboxes, imports, billing, workspace, setup) to mark only those categories. Requires write scope."""
        params = {"category": _cat(category)} if category else None
        return _dict(self._http.request("POST", "/notifications/read-all", params=params))


class AsyncNotificationsResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(self, *, page: Any = None, page_size: Any = None, unread: Any = None, category: Any = None) -> Any:
        """One page of the key creator's notifications, newest first. category is replies, campaigns, inboxes, imports, billing, workspace, setup or setup (a comma-separated string or a list). Check meta.hasMore for another page. Requires read scope."""
        return _dict(await self._http.request("GET", "/notifications", params=_params(page, page_size, unread, category)))

    async def category_counts(self, *, unread: Any = None) -> Any:
        """How many notifications sit in each category (the numbers on the filter pills). Pass unread=True to count only unread ones. Requires read scope."""
        return _dict(await self._http.request("GET", "/notifications/category-counts", params=_params(None, None, unread)))

    async def unread_count(self) -> Any:
        """How many notifications are not read yet. Requires read scope."""
        return _dict(await self._http.request("GET", "/notifications/unread-count"))

    async def mark_read(self, notification_id: str) -> Any:
        """Mark one notification as read. Idempotent. Requires write scope."""
        return _dict(await self._http.request("POST", f"/notifications/{notification_id}/read"))

    async def mark_all_read(self, *, category: Any = None) -> Any:
        """Mark every unread notification as read. Pass category (a comma-separated string or a list of replies, campaigns, inboxes, imports, billing, workspace, setup) to mark only those categories. Requires write scope."""
        params = {"category": _cat(category)} if category else None
        return _dict(await self._http.request("POST", "/notifications/read-all", params=params))
