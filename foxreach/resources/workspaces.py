from __future__ import annotations

from typing import Any, List, TYPE_CHECKING

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


def _rows(result: Any) -> List[dict]:
    if isinstance(result, dict):
        result = result.get("data", [])
    return list(result) if isinstance(result, list) else []


class WorkspacesResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(self) -> List[dict]:
        """Workspaces this key can act as: its own and, for an Agency workspace, its clients.

        Each item has ``id``, ``name`` and ``is_agency_client``. Pass an id as
        ``workspace_id`` when constructing the client to act as that workspace.
        """
        return _rows(self._http.request("GET", "/workspaces"))

    def create(self, name: str) -> dict:
        """Create a workspace owned by the key's creator. Needs the admin scope; counts toward the plan's workspace cap."""
        result = self._http.request("POST", "/workspaces", json_body={"name": name})
        return result.get("data", result) if isinstance(result, dict) else {}

    def delete(self, workspace_id: str, *, confirm: bool) -> dict:
        """Permanently delete a workspace and all of its data. ``confirm=True`` is required. Needs the admin scope.

        Refused with 409 while the workspace has a live paid subscription, and with 400 for the key's own or a personal workspace.
        """
        result = self._http.request("DELETE", f"/workspaces/{workspace_id}", params={"confirm": "true" if confirm else "false"})
        return result.get("data", result) if isinstance(result, dict) else {}


class AsyncWorkspacesResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(self) -> List[dict]:
        """Workspaces this key can act as. See WorkspacesResource.list."""
        return _rows(await self._http.request("GET", "/workspaces"))

    async def create(self, name: str) -> dict:
        """Async variant of ``WorkspacesResource.create``."""
        result = await self._http.request("POST", "/workspaces", json_body={"name": name})
        return result.get("data", result) if isinstance(result, dict) else {}

    async def delete(self, workspace_id: str, *, confirm: bool) -> dict:
        """Async variant of ``WorkspacesResource.delete``."""
        result = await self._http.request("DELETE", f"/workspaces/{workspace_id}", params={"confirm": "true" if confirm else "false"})
        return result.get("data", result) if isinstance(result, dict) else {}
