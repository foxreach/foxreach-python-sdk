from __future__ import annotations

from typing import Any, Dict, List, Optional, TYPE_CHECKING

from .._pagination import (
    AsyncPaginatedResponse,
    PaginatedResponse,
    _async_fetch_page,
    _fetch_page,
)

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


def _pa3_data(result: Any) -> Any:
    if isinstance(result, dict) and "data" in result and "meta" not in result:
        return result["data"]
    return result


def _inbox_item(data: dict) -> dict:
    return data


def _inbox_params(page: int, page_size: int, workspace_id: Optional[str], category: Optional[str], unread: Optional[bool]) -> Dict[str, Any]:
    return {"page": page, "pageSize": page_size, "workspaceId": workspace_id, "category": category, "unread": unread}


class AgencyResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def overview(self) -> Any:
        """Totals across the client workspaces the key can read. Requires read scope on an Agency key."""
        result = self._http.request("GET", "/agency/overview")
        return _pa3_data(result)

    def list_clients(self) -> Any:
        """List the client workspaces the key can read, with health and usage. Requires read scope."""
        result = self._http.request("GET", "/agency/clients")
        return _pa3_data(result)

    def list_inbox(
        self,
        page: int = 1,
        page_size: int = 25,
        workspace_id: Optional[str] = None,
        category: Optional[str] = None,
        unread: Optional[bool] = None,
    ) -> PaginatedResponse[dict]:
        """Replies across the client workspaces the key can read, newest first. Read only: nothing is marked read.
        category is interested, not_interested, out_of_office, bounce, unsubscribe or uncategorized.
        Requires read scope on an Agency key."""
        params = _inbox_params(page, page_size, workspace_id, category, unread)
        return _fetch_page(self._http, "/agency/inbox", params, _inbox_item)

    def create_client(self, name: Any) -> Any:
        """Create a client workspace. Needs a key created by the agency owner."""
        body = {k: v for k, v in {"name": name}.items() if v is not None}
        result = self._http.request("POST", "/agency/clients", json_body=body)
        return _pa3_data(result)

    def rename_client(self, client_id: Any, name: Any) -> Any:
        """Rename a client workspace. Needs a key created by the agency owner."""
        body = {k: v for k, v in {"name": name}.items() if v is not None}
        result = self._http.request("PATCH", f"/agency/clients/{client_id}", json_body=body)
        return _pa3_data(result)

    def set_client_send_cap(self, client_id: Any, monthly_send_cap: Optional[int]) -> Any:
        """Cap the campaign emails a client workspace may send per month (None removes the cap).
        Needs a key created by the agency owner."""
        result = self._http.request("PATCH", f"/agency/clients/{client_id}", json_body={"monthlySendCap": monthly_send_cap})
        return _pa3_data(result)

    def set_client_copy_approval(self, client_id: Any, required: bool) -> Any:
        """Make campaigns in a client workspace wait for the client to approve
        their copy (True), or stop that (False). Needs a key created by the agency owner."""
        result = self._http.request("PATCH", f"/agency/clients/{client_id}", json_body={"requireCopyApproval": bool(required)})
        return _pa3_data(result)

    def delete_client(self, client_id: Any) -> Any:
        """Permanently delete a client workspace and its data. Irreversible.
        Refused with 409 while the client has a live paid subscription."""
        result = self._http.request("DELETE", f"/agency/clients/{client_id}")
        return _pa3_data(result)

    def get_branding(self) -> Any:
        """Read the branding shown inside the agency's workspaces. Needs a key with the read scope created by the agency owner."""
        result = self._http.request("GET", "/agency/branding")
        return _pa3_data(result)

    def update_branding(self, *, brand_name: Any = None, logo_url: Any = None, favicon_url: Any = None, primary_color: Any = None, accent_color: Any = None, hide_watermark: Any = None) -> Any:
        """Change the branding fields you pass. Needs a key created by the agency owner."""
        body = {k: v for k, v in {"brand_name": brand_name, "logo_url": logo_url, "favicon_url": favicon_url, "primary_color": primary_color, "accent_color": accent_color, "hide_watermark": hide_watermark}.items() if v is not None}
        result = self._http.request("PUT", "/agency/branding", json_body=body)
        return _pa3_data(result)

    def list_team(self) -> Any:
        """List the agency team with the client workspaces each person can open. Needs a key with the read scope created by the agency owner."""
        result = self._http.request("GET", "/agency/team")
        return _pa3_data(result)

    def list_team_invites(self) -> Any:
        """Invites sent to people with no FoxReach account, not accepted yet. Needs a key with the read scope created by the agency owner."""
        result = self._http.request("GET", "/agency/team/invites")
        return _pa3_data(result)

    def invite_team_member(self, email: str, *, role: str = "member", workspace_ids: Optional[List[str]] = None) -> Any:
        """Add someone to the team, or invite them by email when they have no account.
        role is "manager" or "member". Needs a key with the admin scope created by the agency owner."""
        body = {"email": email, "role": role, "workspace_ids": workspace_ids or []}
        result = self._http.request("POST", "/agency/team/invite", json_body=body)
        return _pa3_data(result)

    def update_team_member(self, member_id: str, *, role: Optional[str] = None, workspace_ids: Optional[List[str]] = None) -> Any:
        """Change a teammate's role and/or the exact set of client workspaces. Needs a key with the admin scope created by the agency owner."""
        body = {k: v for k, v in {"role": role, "workspace_ids": workspace_ids}.items() if v is not None}
        result = self._http.request("PATCH", f"/agency/team/{member_id}", json_body=body)
        return _pa3_data(result)

    def remove_team_member(self, member_id: str) -> Any:
        """Remove a teammate and the client access the agency gave them. Needs a key with the admin scope created by the agency owner."""
        result = self._http.request("DELETE", f"/agency/team/{member_id}")
        return _pa3_data(result)

    def cancel_team_invite(self, email: str) -> Any:
        """Withdraw every pending invite to an email. Needs a key with the admin scope created by the agency owner."""
        result = self._http.request("DELETE", "/agency/team/invites", params={"email": email})
        return _pa3_data(result)


class AsyncAgencyResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def overview(self) -> Any:
        """Totals across the client workspaces the key can read. Requires read scope on an Agency key."""
        result = await self._http.request("GET", "/agency/overview")
        return _pa3_data(result)

    async def list_clients(self) -> Any:
        """List the client workspaces the key can read, with health and usage. Requires read scope."""
        result = await self._http.request("GET", "/agency/clients")
        return _pa3_data(result)

    async def list_inbox(
        self,
        page: int = 1,
        page_size: int = 25,
        workspace_id: Optional[str] = None,
        category: Optional[str] = None,
        unread: Optional[bool] = None,
    ) -> AsyncPaginatedResponse[dict]:
        """Replies across the client workspaces the key can read, newest first. Read only: nothing is marked read.
        category is interested, not_interested, out_of_office, bounce, unsubscribe or uncategorized.
        Requires read scope on an Agency key."""
        params = _inbox_params(page, page_size, workspace_id, category, unread)
        return await _async_fetch_page(self._http, "/agency/inbox", params, _inbox_item)

    async def create_client(self, name: Any) -> Any:
        """Create a client workspace. Needs a key created by the agency owner."""
        body = {k: v for k, v in {"name": name}.items() if v is not None}
        result = await self._http.request("POST", "/agency/clients", json_body=body)
        return _pa3_data(result)

    async def rename_client(self, client_id: Any, name: Any) -> Any:
        """Rename a client workspace. Needs a key created by the agency owner."""
        body = {k: v for k, v in {"name": name}.items() if v is not None}
        result = await self._http.request("PATCH", f"/agency/clients/{client_id}", json_body=body)
        return _pa3_data(result)

    async def set_client_send_cap(self, client_id: Any, monthly_send_cap: Optional[int]) -> Any:
        """Cap the campaign emails a client workspace may send per month (None removes the cap).
        Needs a key created by the agency owner."""
        result = await self._http.request("PATCH", f"/agency/clients/{client_id}", json_body={"monthlySendCap": monthly_send_cap})
        return _pa3_data(result)

    async def set_client_copy_approval(self, client_id: Any, required: bool) -> Any:
        """Make campaigns in a client workspace wait for the client to approve
        their copy (True), or stop that (False). Needs a key created by the agency owner."""
        result = await self._http.request("PATCH", f"/agency/clients/{client_id}", json_body={"requireCopyApproval": bool(required)})
        return _pa3_data(result)

    async def delete_client(self, client_id: Any) -> Any:
        """Permanently delete a client workspace and its data. Irreversible.
        Refused with 409 while the client has a live paid subscription."""
        result = await self._http.request("DELETE", f"/agency/clients/{client_id}")
        return _pa3_data(result)

    async def get_branding(self) -> Any:
        """Read the branding shown inside the agency's workspaces. Needs a key with the read scope created by the agency owner."""
        result = await self._http.request("GET", "/agency/branding")
        return _pa3_data(result)

    async def update_branding(self, *, brand_name: Any = None, logo_url: Any = None, favicon_url: Any = None, primary_color: Any = None, accent_color: Any = None, hide_watermark: Any = None) -> Any:
        """Change the branding fields you pass. Needs a key created by the agency owner."""
        body = {k: v for k, v in {"brand_name": brand_name, "logo_url": logo_url, "favicon_url": favicon_url, "primary_color": primary_color, "accent_color": accent_color, "hide_watermark": hide_watermark}.items() if v is not None}
        result = await self._http.request("PUT", "/agency/branding", json_body=body)
        return _pa3_data(result)

    async def list_team(self) -> Any:
        """List the agency team with the client workspaces each person can open. Needs a key with the read scope created by the agency owner."""
        result = await self._http.request("GET", "/agency/team")
        return _pa3_data(result)

    async def list_team_invites(self) -> Any:
        """Invites sent to people with no FoxReach account, not accepted yet. Needs a key with the read scope created by the agency owner."""
        result = await self._http.request("GET", "/agency/team/invites")
        return _pa3_data(result)

    async def invite_team_member(self, email: str, *, role: str = "member", workspace_ids: Optional[List[str]] = None) -> Any:
        """Add someone to the team, or invite them by email when they have no account.
        role is "manager" or "member". Needs a key with the admin scope created by the agency owner."""
        body = {"email": email, "role": role, "workspace_ids": workspace_ids or []}
        result = await self._http.request("POST", "/agency/team/invite", json_body=body)
        return _pa3_data(result)

    async def update_team_member(self, member_id: str, *, role: Optional[str] = None, workspace_ids: Optional[List[str]] = None) -> Any:
        """Change a teammate's role and/or the exact set of client workspaces. Needs a key with the admin scope created by the agency owner."""
        body = {k: v for k, v in {"role": role, "workspace_ids": workspace_ids}.items() if v is not None}
        result = await self._http.request("PATCH", f"/agency/team/{member_id}", json_body=body)
        return _pa3_data(result)

    async def remove_team_member(self, member_id: str) -> Any:
        """Remove a teammate and the client access the agency gave them. Needs a key with the admin scope created by the agency owner."""
        result = await self._http.request("DELETE", f"/agency/team/{member_id}")
        return _pa3_data(result)

    async def cancel_team_invite(self, email: str) -> Any:
        """Withdraw every pending invite to an email. Needs a key with the admin scope created by the agency owner."""
        result = await self._http.request("DELETE", "/agency/team/invites", params={"email": email})
        return _pa3_data(result)
