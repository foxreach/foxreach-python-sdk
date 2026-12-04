from __future__ import annotations

from typing import Any, Dict, List, Optional, TYPE_CHECKING

from .._pagination import (
    PaginatedResponse,
    AsyncPaginatedResponse,
    _fetch_page,
    _async_fetch_page,
)
from .leads import _job, _selection
from ..types import Job

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


def _unwrap(result: Any) -> Any:
    if isinstance(result, dict) and "data" in result:
        return result["data"]
    return result


def _list_params(search: Optional[str], counts: bool, page: int, page_size: int) -> Dict[str, Any]:
    return {"search": search, "counts": "true" if counts else None, "page": page, "pageSize": page_size}


def _fields(name: Optional[str], color: Optional[str]) -> Dict[str, Any]:
    return {k: v for k, v in {"name": name, "color": color}.items() if v is not None}


class LeadListsResource:
    """Lead lists: lead-type tags, the same rows as ``client.tags`` with ``type="lead"``.
    To read a list's leads use ``client.leads.list(tags=<list name>)``."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self, *, search: Optional[str] = None, counts: bool = False, page: int = 1, page_size: int = 50,
    ) -> PaginatedResponse[dict]:
        """counts=True adds ``lead_count`` to each list on the page."""
        return _fetch_page(self._http, "/lead-lists", _list_params(search, counts, page, page_size), lambda d: d)

    def get(self, list_id: str) -> dict:
        return _unwrap(self._http.request("GET", f"/lead-lists/{list_id}")) or {}

    def create(self, name: str, *, color: Optional[str] = None) -> dict:
        """The name is lowercased. 409 when a list with that name exists."""
        return _unwrap(self._http.request("POST", "/lead-lists", json_body={"name": name, **_fields(None, color)})) or {}

    def update(self, list_id: str, *, name: Optional[str] = None, color: Optional[str] = None) -> dict:
        return _unwrap(self._http.request("PATCH", f"/lead-lists/{list_id}", json_body=_fields(name, color))) or {}

    def delete(self, list_id: str) -> None:
        """Deletes the list. The leads on it are kept."""
        self._http.request("DELETE", f"/lead-lists/{list_id}")

    def add_leads(
        self, list_id: str, *, lead_ids: Optional[List[str]] = None, filter: Optional[Dict[str, Any]] = None,
    ) -> Job:
        """Add leads to the list. Up to 1,000 finish in the call; more return a pending job to poll with ``client.jobs.get``."""
        return _job(self._http.request("POST", f"/lead-lists/{list_id}/leads", json_body=_selection(lead_ids, filter)))

    def remove_leads(
        self, list_id: str, *, lead_ids: Optional[List[str]] = None, filter: Optional[Dict[str, Any]] = None,
    ) -> Job:
        """Remove leads from the list (they are not deleted)."""
        return _job(self._http.request("POST", f"/lead-lists/{list_id}/leads/remove", json_body=_selection(lead_ids, filter)))

    def verification_stats(self, list_id: str) -> dict:
        """``total``, ``good``, ``bad``, ``unknown``, ``unchecked`` and ``other`` counts of the list's live leads."""
        return _unwrap(self._http.request("GET", f"/lead-lists/{list_id}/verification-stats")) or {}


class AsyncLeadListsResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(
        self, *, search: Optional[str] = None, counts: bool = False, page: int = 1, page_size: int = 50,
    ) -> AsyncPaginatedResponse[dict]:
        return await _async_fetch_page(self._http, "/lead-lists", _list_params(search, counts, page, page_size), lambda d: d)

    async def get(self, list_id: str) -> dict:
        return _unwrap(await self._http.request("GET", f"/lead-lists/{list_id}")) or {}

    async def create(self, name: str, *, color: Optional[str] = None) -> dict:
        return _unwrap(await self._http.request("POST", "/lead-lists", json_body={"name": name, **_fields(None, color)})) or {}

    async def update(self, list_id: str, *, name: Optional[str] = None, color: Optional[str] = None) -> dict:
        return _unwrap(await self._http.request("PATCH", f"/lead-lists/{list_id}", json_body=_fields(name, color))) or {}

    async def delete(self, list_id: str) -> None:
        await self._http.request("DELETE", f"/lead-lists/{list_id}")

    async def add_leads(
        self, list_id: str, *, lead_ids: Optional[List[str]] = None, filter: Optional[Dict[str, Any]] = None,
    ) -> Job:
        return _job(await self._http.request("POST", f"/lead-lists/{list_id}/leads", json_body=_selection(lead_ids, filter)))

    async def remove_leads(
        self, list_id: str, *, lead_ids: Optional[List[str]] = None, filter: Optional[Dict[str, Any]] = None,
    ) -> Job:
        return _job(await self._http.request("POST", f"/lead-lists/{list_id}/leads/remove", json_body=_selection(lead_ids, filter)))

    async def verification_stats(self, list_id: str) -> dict:
        return _unwrap(await self._http.request("GET", f"/lead-lists/{list_id}/verification-stats")) or {}
