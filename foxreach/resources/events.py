from __future__ import annotations

from typing import Any, Dict, Optional, TYPE_CHECKING

from .._pagination import (
    PaginatedResponse,
    AsyncPaginatedResponse,
    _fetch_page,
    _async_fetch_page,
)

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


def _params(page: int, page_size: int, type: Optional[str], start_date: Optional[str], end_date: Optional[str]) -> Dict[str, Any]:
    return {"page": page, "pageSize": page_size, "type": type, "startDate": start_date, "endDate": end_date}


def _window(start_date: Optional[str], end_date: Optional[str]) -> Dict[str, Any]:
    return {k: v for k, v in (("startDate", start_date), ("endDate", end_date)) if v}


class EventsResource:
    """The workspace event log (``GET /events``). Not the subscribable event types:
    that is ``client.webhooks.list_events()``."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        type: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> PaginatedResponse[dict]:
        return _fetch_page(self._http, "/events", _params(page, page_size, type, start_date, end_date), lambda d: d)

    def get(self, event_id: str) -> dict:
        """One stored event: ``id``, ``type``, ``payload``, ``created_at``. Raises NotFoundError for another workspace's or an internal event."""
        result = self._http.request("GET", f"/events/{event_id}")
        return result.get("data", result) if isinstance(result, dict) else {}

    def summary(self, *, start_date: Optional[str] = None, end_date: Optional[str] = None) -> dict:
        """Event counts by type and delivery counts by status. The window is at most 90 days and defaults to the last 30."""
        result = self._http.request("GET", "/events/summary", params=_window(start_date, end_date))
        return result.get("data", result) if isinstance(result, dict) else {}

    def summary_by_date(self, *, start_date: Optional[str] = None, end_date: Optional[str] = None) -> dict:
        """The same counts per UTC day, zero days included: ``{"from", "to", "days": [...]}``."""
        result = self._http.request("GET", "/events/summary-by-date", params=_window(start_date, end_date))
        return result.get("data", result) if isinstance(result, dict) else {}


class AsyncEventsResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(
        self,
        *,
        type: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        page: int = 1,
        page_size: int = 50,
    ) -> AsyncPaginatedResponse[dict]:
        return await _async_fetch_page(self._http, "/events", _params(page, page_size, type, start_date, end_date), lambda d: d)

    async def get(self, event_id: str) -> dict:
        """Async variant of ``EventsResource.get``."""
        result = await self._http.request("GET", f"/events/{event_id}")
        return result.get("data", result) if isinstance(result, dict) else {}

    async def summary(self, *, start_date: Optional[str] = None, end_date: Optional[str] = None) -> dict:
        """Async variant of ``EventsResource.summary``."""
        result = await self._http.request("GET", "/events/summary", params=_window(start_date, end_date))
        return result.get("data", result) if isinstance(result, dict) else {}

    async def summary_by_date(self, *, start_date: Optional[str] = None, end_date: Optional[str] = None) -> dict:
        """Async variant of ``EventsResource.summary_by_date``."""
        result = await self._http.request("GET", "/events/summary-by-date", params=_window(start_date, end_date))
        return result.get("data", result) if isinstance(result, dict) else {}
