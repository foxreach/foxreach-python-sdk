from __future__ import annotations

from typing import Any, List, Optional, TYPE_CHECKING
from urllib.parse import quote

from ..types import LeadField

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


def _unwrap(result: Any) -> Any:
    if isinstance(result, dict) and "data" in result:
        return result["data"]
    return result


def _make_field(data: dict) -> LeadField:
    return LeadField(
        id=data.get("id"),
        key=data.get("key", ""),
        type=data.get("type", "text"),
        options=list(data.get("options") or []),
        position=data.get("position"),
        defined=bool(data.get("defined", False)),
        lead_count=int(data.get("lead_count", data.get("leadCount", 0)) or 0),
    )


def _body(key: Optional[str], type: Optional[str], options: Optional[List[str]], position: Optional[int] = None) -> dict:
    return {k: v for k, v in {"key": key, "type": type, "options": options, "position": position}.items() if v is not None}


def _path(key: str) -> str:
    # Field names may contain spaces or slashes; encode every reserved character.
    return f"/lead-fields/{quote(key, safe='')}"


class LeadFieldsResource:
    """Workspace lead custom fields: typed keys of `Lead.custom_fields`."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(self) -> List[LeadField]:
        """Defined fields in order, then keys leads carry without a definition (defined=False)."""
        entries = _unwrap(self._http.request("GET", "/lead-fields"))
        return [_make_field(e) for e in entries] if isinstance(entries, list) else []

    def create(self, key: str, *, type: str = "text", options: Optional[List[str]] = None) -> LeadField:
        """type: text, number, date, url or select (select needs options)."""
        return _make_field(_unwrap(self._http.request("POST", "/lead-fields", json_body=_body(key, type, options))))

    def update(
        self, key: str, *, new_key: Optional[str] = None, type: Optional[str] = None,
        options: Optional[List[str]] = None, position: Optional[int] = None,
    ) -> LeadField:
        """A new_key renames the field on every lead in the workspace."""
        return _make_field(_unwrap(self._http.request("PATCH", _path(key), json_body=_body(new_key, type, options, position))))

    def delete(self, key: str) -> int:
        """Delete the field and its value on every lead. Returns how many leads changed."""
        result = _unwrap(self._http.request("DELETE", _path(key)))
        return int(result.get("leads_updated", result.get("leadsUpdated", 0)) or 0) if isinstance(result, dict) else 0


class AsyncLeadFieldsResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(self) -> List[LeadField]:
        """Async variant of `LeadFieldsResource.list`."""
        entries = _unwrap(await self._http.request("GET", "/lead-fields"))
        return [_make_field(e) for e in entries] if isinstance(entries, list) else []

    async def create(self, key: str, *, type: str = "text", options: Optional[List[str]] = None) -> LeadField:
        return _make_field(_unwrap(await self._http.request("POST", "/lead-fields", json_body=_body(key, type, options))))

    async def update(
        self, key: str, *, new_key: Optional[str] = None, type: Optional[str] = None,
        options: Optional[List[str]] = None, position: Optional[int] = None,
    ) -> LeadField:
        return _make_field(_unwrap(await self._http.request("PATCH", _path(key), json_body=_body(new_key, type, options, position))))

    async def delete(self, key: str) -> int:
        result = _unwrap(await self._http.request("DELETE", _path(key)))
        return int(result.get("leads_updated", result.get("leadsUpdated", 0)) or 0) if isinstance(result, dict) else 0
