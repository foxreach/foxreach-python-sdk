from __future__ import annotations

from typing import Any, Dict, List, Optional, TYPE_CHECKING

from .._pagination import (
    PaginatedResponse,
    AsyncPaginatedResponse,
    _fetch_page,
    _async_fetch_page,
)

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


def _unwrap(result: Any) -> Any:
    if isinstance(result, dict) and "data" in result:
        return result["data"]
    return result


def _list_params(type: Optional[str], search: Optional[str], counts: bool, page: int, page_size: int) -> Dict[str, Any]:
    return {"type": type, "search": search, "counts": "true" if counts else None, "page": page, "pageSize": page_size}


def _mapping_params(resource_type: str, tag_ids: Optional[List[str]], resource_ids: Optional[List[str]], page: int, page_size: int) -> Dict[str, Any]:
    return {
        "resourceType": resource_type,
        "tagIds": ",".join(tag_ids) if tag_ids else None,
        "resourceIds": ",".join(resource_ids) if resource_ids else None,
        "page": page,
        "pageSize": page_size,
    }


def _toggle_body(tag_ids: List[str], resource_type: str, resource_ids: List[str], assign: bool) -> Dict[str, Any]:
    return {"tagIds": tag_ids, "resourceType": resource_type, "resourceIds": resource_ids, "assign": assign}


def _fields(name: Optional[str], color: Optional[str]) -> Dict[str, Any]:
    return {k: v for k, v in {"name": name, "color": color}.items() if v is not None}


class TagsResource:
    """Lead, campaign and email account tags by id. Warmup tags are ``client.warmup.*_tag``."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self, *, type: Optional[str] = None, search: Optional[str] = None, counts: bool = False,
        page: int = 1, page_size: int = 50,
    ) -> PaginatedResponse[dict]:
        """type: lead, campaign or account. counts=True adds ``resource_count`` to each tag."""
        return _fetch_page(self._http, "/tags", _list_params(type, search, counts, page, page_size), lambda d: d)

    def get(self, tag_id: str) -> dict:
        return _unwrap(self._http.request("GET", f"/tags/{tag_id}")) or {}

    def create(self, name: str, type: str, *, color: Optional[str] = None) -> dict:
        """type: lead, campaign or account. A lead tag's name is lowercased."""
        body = {"name": name, "type": type, **_fields(None, color)}
        return _unwrap(self._http.request("POST", "/tags", json_body=body)) or {}

    def update(self, tag_id: str, *, name: Optional[str] = None, color: Optional[str] = None) -> dict:
        return _unwrap(self._http.request("PATCH", f"/tags/{tag_id}", json_body=_fields(name, color))) or {}

    def delete(self, tag_id: str) -> None:
        """Deletes the tag and detaches it from every resource."""
        self._http.request("DELETE", f"/tags/{tag_id}")

    def assign(self, tag_ids: List[str], resource_type: str, resource_ids: List[str]) -> dict:
        """Attach up to 10 tags to up to 1,000 resources (lead, campaign or email_account). Returns ``assigned``, ``matched`` and ``not_found``."""
        body = _toggle_body(tag_ids, resource_type, resource_ids, True)
        return _unwrap(self._http.request("POST", "/tags/toggle", json_body=body)) or {}

    def unassign(self, tag_ids: List[str], resource_type: str, resource_ids: List[str]) -> dict:
        """Detach tags. Returns ``unassigned``, ``matched`` and ``not_found``."""
        body = _toggle_body(tag_ids, resource_type, resource_ids, False)
        return _unwrap(self._http.request("POST", "/tags/toggle", json_body=body)) or {}

    def mappings(
        self, resource_type: str, *, tag_ids: Optional[List[str]] = None, resource_ids: Optional[List[str]] = None,
        page: int = 1, page_size: int = 50,
    ) -> PaginatedResponse[dict]:
        """Which tags are on which resources. For leads, ``resource_ids`` (up to 100) is required."""
        return _fetch_page(self._http, "/tags/mappings", _mapping_params(resource_type, tag_ids, resource_ids, page, page_size), lambda d: d)


class AsyncTagsResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(
        self, *, type: Optional[str] = None, search: Optional[str] = None, counts: bool = False,
        page: int = 1, page_size: int = 50,
    ) -> AsyncPaginatedResponse[dict]:
        return await _async_fetch_page(self._http, "/tags", _list_params(type, search, counts, page, page_size), lambda d: d)

    async def get(self, tag_id: str) -> dict:
        return _unwrap(await self._http.request("GET", f"/tags/{tag_id}")) or {}

    async def create(self, name: str, type: str, *, color: Optional[str] = None) -> dict:
        body = {"name": name, "type": type, **_fields(None, color)}
        return _unwrap(await self._http.request("POST", "/tags", json_body=body)) or {}

    async def update(self, tag_id: str, *, name: Optional[str] = None, color: Optional[str] = None) -> dict:
        return _unwrap(await self._http.request("PATCH", f"/tags/{tag_id}", json_body=_fields(name, color))) or {}

    async def delete(self, tag_id: str) -> None:
        await self._http.request("DELETE", f"/tags/{tag_id}")

    async def assign(self, tag_ids: List[str], resource_type: str, resource_ids: List[str]) -> dict:
        body = _toggle_body(tag_ids, resource_type, resource_ids, True)
        return _unwrap(await self._http.request("POST", "/tags/toggle", json_body=body)) or {}

    async def unassign(self, tag_ids: List[str], resource_type: str, resource_ids: List[str]) -> dict:
        body = _toggle_body(tag_ids, resource_type, resource_ids, False)
        return _unwrap(await self._http.request("POST", "/tags/toggle", json_body=body)) or {}

    async def mappings(
        self, resource_type: str, *, tag_ids: Optional[List[str]] = None, resource_ids: Optional[List[str]] = None,
        page: int = 1, page_size: int = 50,
    ) -> AsyncPaginatedResponse[dict]:
        return await _async_fetch_page(self._http, "/tags/mappings", _mapping_params(resource_type, tag_ids, resource_ids, page, page_size), lambda d: d)
