from __future__ import annotations

from dataclasses import asdict
from typing import Any, Dict, List, Optional, TYPE_CHECKING

from ..types import (
    BulkAccountResult, BulkAccountsResult, EmailAccount, EmailAccountCreate, EmailAccountUpdate, HealthPayload,
    ReconnectRequest,
)
from .._pagination import (
    PaginatedResponse,
    AsyncPaginatedResponse,
    _fetch_page,
    _async_fetch_page,
)

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


def _make_bulk_result(result: Any) -> BulkAccountsResult:
    data = _unwrap(result) if isinstance(result, dict) else {}
    data = data if isinstance(data, dict) else {}
    return BulkAccountsResult(
        results=[
            BulkAccountResult(id=r.get("id", ""), ok=bool(r.get("ok")), error=r.get("error"))
            for r in data.get("results", [])
        ],
        succeeded=data.get("succeeded", 0),
        failed=data.get("failed", 0),
    )


def _make_email_account(data: dict) -> EmailAccount:
    return EmailAccount(
        id=data.get("id", ""),
        email=data.get("email", ""),
        display_name=data.get("display_name"),
        provider=data.get("provider"),
        daily_limit=data.get("daily_limit", 15),
        sent_today=data.get("sent_today", 0),
        is_active=data.get("is_active", True),
        warmup_enabled=data.get("warmup_enabled", False),
        health_score=data.get("health_score"),
        bounce_rate=data.get("bounce_rate"),
        reply_rate=data.get("reply_rate"),
        connection_status=data.get("connection_status"),
        created_at=data.get("created_at"),
        updated_at=data.get("updated_at"),
        sending_paused_at=data.get("sending_paused_at"),
        sending_paused_reason=data.get("sending_paused_reason"),
        needs_reconnect=bool(data.get("needs_reconnect", False)),
        warmup_start=data.get("warmup_start"),
        last_error=data.get("last_error"),
        issue=data.get("issue"),
    )


def _unwrap(result: Any) -> Any:
    if isinstance(result, dict) and "data" in result:
        return result["data"]
    return result


def _make_health_payload(data: dict) -> HealthPayload:
    return HealthPayload(
        health_score=data.get("healthScore", data.get("health_score")),
        health_basis=data.get("healthBasis", data.get("health_basis")),
        bounce_7d=data.get("bounce7d", data.get("bounce_7d")),
        warmup_enabled=data.get("warmupEnabled", data.get("warmup_enabled")),
        warmup_progress=data.get("warmupProgress", data.get("warmup_progress")),
    )


class EmailAccountsResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        page: int = 1,
        page_size: int = 50,
        tag_id: Optional[str] = None,
    ) -> PaginatedResponse[EmailAccount]:
        params: Dict[str, Any] = {"page": page, "pageSize": page_size, "tagId": tag_id}
        return _fetch_page(self._http, "/email-accounts", params, _make_email_account)

    def get(self, account_id: str) -> EmailAccount:
        result = self._http.request("GET", f"/email-accounts/{account_id}")
        return _make_email_account(_unwrap(result))

    def delete(self, account_id: str) -> None:
        self._http.request("DELETE", f"/email-accounts/{account_id}")

    def create(self, data: EmailAccountCreate) -> EmailAccount:
        """Create a new email account with SMTP/IMAP credentials. Requires write scope."""
        body = {k: v for k, v in asdict(data).items() if v is not None}
        result = self._http.request("POST", "/email-accounts", json_body=body)
        return _make_email_account(_unwrap(result))

    def update(self, account_id: str, data: EmailAccountUpdate) -> EmailAccount:
        """Update an email account's settings. Requires write scope."""
        body = {k: v for k, v in asdict(data).items() if v is not None}
        result = self._http.request("PATCH", f"/email-accounts/{account_id}", json_body=body)
        return _make_email_account(_unwrap(result))

    def reconnect(self, account_id: str, data: ReconnectRequest) -> EmailAccount:
        """Reconnect an account with a new app password, and new mail servers when
        they changed too. Requires write scope."""
        body = {k: v for k, v in asdict(data).items() if v is not None}
        result = self._http.request("POST", f"/email-accounts/{account_id}/reconnect", json_body=body)
        return _make_email_account(_unwrap(result))

    def enable_warmup(
        self, account_id: str, *, restart: bool = False, current_per_day: Optional[int] = None,
    ) -> EmailAccount:
        """Enable warmup for an account. An account that warmed before resumes its
        ramp where it stopped (at half after more than 30 days without warmup
        sends); an account that is already warming is left as it is.
        ``restart=True`` starts the ramp over at day 0. ``current_per_day`` (already
        warmed up) starts the ramp on the day that matches that many warmup emails a
        day, 1 up to the account's warmup daily limit; also on an account that is
        already warming. Requires write scope."""
        body: Dict[str, Any] = {"restart": True} if restart else {}
        if current_per_day is not None:
            body["warmupCurrentPerDay"] = current_per_day
        result = self._http.request("POST", f"/email-accounts/{account_id}/warmup/enable", json_body=body)
        return _make_email_account(_unwrap(result))

    def disable_warmup(self, account_id: str) -> EmailAccount:
        """Disable warmup for an account. Requires write scope."""
        result = self._http.request("POST", f"/email-accounts/{account_id}/warmup/disable")
        return _make_email_account(_unwrap(result))

    def pause_sending(self, account_id: str, *, reason: Optional[str] = None) -> EmailAccount:
        """Stop campaign email from this account. Its queued sends go out from the
        campaign's other accounts; replies, manual replies and warmup carry on.
        ``reason`` (up to 200 characters) is kept in the audit log. Requires write scope."""
        body = {"reason": reason} if reason else {}
        result = self._http.request("POST", f"/email-accounts/{account_id}/pause", json_body=body)
        return _make_email_account(_unwrap(result))

    def resume_sending(self, account_id: str) -> EmailAccount:
        """Let campaigns send from a paused account again. Requires write scope."""
        result = self._http.request("POST", f"/email-accounts/{account_id}/resume", json_body={})
        return _make_email_account(_unwrap(result))

    def bulk_enable_warmup(
        self, account_ids: List[str], *, restart: bool = False, current_per_day: Optional[int] = None,
    ) -> BulkAccountsResult:
        """Enable warmup on up to 100 accounts, one at a time, with the single-account rules
        (plan cap, resume or restart). Some ids can fail while others change: read ``results``.
        Requires write scope."""
        body: Dict[str, Any] = {"accountIds": account_ids}
        if restart:
            body["restart"] = True
        if current_per_day is not None:
            body["warmupCurrentPerDay"] = current_per_day
        return _make_bulk_result(self._http.request("POST", "/email-accounts/warmup/enable", json_body=body))

    def bulk_disable_warmup(self, account_ids: List[str]) -> BulkAccountsResult:
        """Disable warmup on up to 100 accounts. Requires write scope."""
        return _make_bulk_result(
            self._http.request("POST", "/email-accounts/warmup/disable", json_body={"accountIds": account_ids})
        )

    def bulk_pause_sending(self, account_ids: List[str], *, reason: Optional[str] = None) -> BulkAccountsResult:
        """Pause campaign sending on up to 100 accounts. ``reason`` (up to 200 characters) is
        kept in each account's audit entry. Requires write scope."""
        body: Dict[str, Any] = {"accountIds": account_ids}
        if reason:
            body["reason"] = reason
        return _make_bulk_result(self._http.request("POST", "/email-accounts/pause", json_body=body))

    def bulk_resume_sending(self, account_ids: List[str]) -> BulkAccountsResult:
        """Resume campaign sending on up to 100 accounts. Requires write scope."""
        return _make_bulk_result(
            self._http.request("POST", "/email-accounts/resume", json_body={"accountIds": account_ids})
        )

    def move(self, account_ids: List[str], target_workspace_id: str) -> Dict[str, Any]:
        """Move up to 100 accounts between an agency workspace and its client workspaces. Needs
        the ``admin`` and ``write`` scopes on a key of the agency workspace. Campaign assignments
        in the old workspace are removed, queued sends cancelled, tags dropped (``tags_dropped``
        names them) and warmup state travels with the account. Returns ``results`` (one per id,
        with ``ok``, ``code`` and ``error`` when refused), ``succeeded`` and ``failed``."""
        body = {"accountIds": account_ids, "targetWorkspaceId": target_workspace_id}
        result = self._http.request("POST", "/email-accounts/move", json_body=body)
        data = _unwrap(result) if isinstance(result, dict) else {}
        return data if isinstance(data, dict) else {}

    def recheck(self, account_id: str) -> Dict[str, Any]:
        """Check an account with a connection error again now (runs in the background;
        read the account a few seconds later). Once a minute per account. Requires write scope."""
        result = self._http.request("POST", f"/email-accounts/{account_id}/recheck", json_body={})
        return _unwrap(result) if isinstance(result, dict) else {}

    def health_bulk(self, account_ids: List[str]) -> Dict[str, Any]:
        """Health for up to 100 accounts in one call: ``{"accounts": [...], "not_found": [...]}``.
        Each account is the ``health`` record plus its ``id`` (as a plain dict). Requires read scope."""
        result = self._http.request("GET", "/email-accounts/health", params={"ids": ",".join(account_ids)})
        data = _unwrap(result) if isinstance(result, dict) else {}
        return data if isinstance(data, dict) else {}

    def health(self, account_id: str) -> HealthPayload:
        """Deliverability and warmup health metrics.

        healthScore is None until 20 warmup sends are measured.
        """
        result = self._http.request("GET", f"/email-accounts/{account_id}/health")
        data = _unwrap(result) if isinstance(result, dict) else {}
        return _make_health_payload(data if isinstance(data, dict) else {})

    def warmup_detail(self, account_id: str) -> dict:
        """Warmup progress, pool stats, the account's last 20 warmup logs,
        ``last7_days`` (per-day sent, spam, received and rescued counts),
        ``warmup_resume`` (``day``, ``total_days``, ``step_back`` for a stopped
        account that warmed before, else None) and ``warmup_paused`` (warmup is
        on but paused for now; it restarts by itself)."""
        result = self._http.request("GET", f"/email-accounts/{account_id}/warmup")
        return _unwrap(result) if isinstance(result, dict) else {}

    def campaigns(self, account_id: str) -> List[Dict[str, Any]]:
        """Campaigns this account is assigned to (``id``, ``name``, ``status``), newest first."""
        result = self._http.request("GET", f"/email-accounts/{account_id}/campaigns")
        data = _unwrap(result) if isinstance(result, dict) else []
        return data if isinstance(data, list) else []

    def microsoft_oauth_start(self, login_hint: str | None = None) -> dict:
        """Begin connecting a Microsoft 365 or Outlook.com mailbox with Microsoft sign-in.

        Returns a dict with a 'url' key. Open that URL in a browser to finish.
        Requires write scope. 503 until Microsoft sign-in is on for the API.
        """
        params = {"loginHint": login_hint} if login_hint else None
        result = self._http.request("POST", "/email-accounts/microsoft-oauth/start", params=params)
        return _unwrap(result) if isinstance(result, dict) else {}

    def google_oauth_start(self) -> dict:
        """Begin connecting a Google Workspace account with Google sign-in.

        Workspace only: the domain's admin first trusts FoxReach in the Google
        Admin console. Personal Google accounts are refused at the callback;
        connect those with an app password via ``create``.

        Returns a dict with a 'url' key. Open that URL in a browser to complete
        the OAuth consent flow. Requires write scope.
        """
        result = self._http.request("POST", "/email-accounts/google-oauth/start")
        return _unwrap(result) if isinstance(result, dict) else {}

    def test_connection(self, email: Any, password: Any, smtp_host: Any, imap_host: Any, *, smtp_port: Any = None, imap_port: Any = None) -> Any:
        """Check SMTP and IMAP login for a mailbox without saving anything. The password goes to the mail provider only. Requires write scope."""
        body = {k: v for k, v in {"email": email, "password": password, "smtp_host": smtp_host, "imap_host": imap_host, "smtp_port": smtp_port, "imap_port": imap_port}.items() if v is not None}
        result = self._http.request("POST", "/email-accounts/test", json_body=body)
        return _pa3_data(result)

    def check_domain_auth(self, account_id: Any) -> Any:
        """Run a fresh SPF, DKIM and DMARC check for an account's sending domain. Requires write scope."""
        result = self._http.request("POST", f"/email-accounts/{account_id}/domain-auth/check", json_body={})
        return _pa3_data(result)


class AsyncEmailAccountsResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(
        self,
        *,
        page: int = 1,
        page_size: int = 50,
        tag_id: Optional[str] = None,
    ) -> AsyncPaginatedResponse[EmailAccount]:
        params: Dict[str, Any] = {"page": page, "pageSize": page_size, "tagId": tag_id}
        return await _async_fetch_page(self._http, "/email-accounts", params, _make_email_account)

    async def get(self, account_id: str) -> EmailAccount:
        result = await self._http.request("GET", f"/email-accounts/{account_id}")
        return _make_email_account(_unwrap(result))

    async def delete(self, account_id: str) -> None:
        await self._http.request("DELETE", f"/email-accounts/{account_id}")

    async def create(self, data: EmailAccountCreate) -> EmailAccount:
        """Create a new email account with SMTP/IMAP credentials. Requires write scope."""
        body = {k: v for k, v in asdict(data).items() if v is not None}
        result = await self._http.request("POST", "/email-accounts", json_body=body)
        return _make_email_account(_unwrap(result))

    async def update(self, account_id: str, data: EmailAccountUpdate) -> EmailAccount:
        """Update an email account's settings. Requires write scope."""
        body = {k: v for k, v in asdict(data).items() if v is not None}
        result = await self._http.request("PATCH", f"/email-accounts/{account_id}", json_body=body)
        return _make_email_account(_unwrap(result))

    async def reconnect(self, account_id: str, data: ReconnectRequest) -> EmailAccount:
        """Reconnect an account with a new app password, and new mail servers when
        they changed too. Requires write scope."""
        body = {k: v for k, v in asdict(data).items() if v is not None}
        result = await self._http.request("POST", f"/email-accounts/{account_id}/reconnect", json_body=body)
        return _make_email_account(_unwrap(result))

    async def enable_warmup(
        self, account_id: str, *, restart: bool = False, current_per_day: Optional[int] = None,
    ) -> EmailAccount:
        """Enable warmup for an account. An account that warmed before resumes its
        ramp where it stopped (at half after more than 30 days without warmup
        sends); an account that is already warming is left as it is.
        ``restart=True`` starts the ramp over at day 0. ``current_per_day`` (already
        warmed up) starts the ramp on the day that matches that many warmup emails a
        day, 1 up to the account's warmup daily limit; also on an account that is
        already warming. Requires write scope."""
        body: Dict[str, Any] = {"restart": True} if restart else {}
        if current_per_day is not None:
            body["warmupCurrentPerDay"] = current_per_day
        result = await self._http.request("POST", f"/email-accounts/{account_id}/warmup/enable", json_body=body)
        return _make_email_account(_unwrap(result))

    async def disable_warmup(self, account_id: str) -> EmailAccount:
        """Disable warmup for an account. Requires write scope."""
        result = await self._http.request("POST", f"/email-accounts/{account_id}/warmup/disable")
        return _make_email_account(_unwrap(result))

    async def pause_sending(self, account_id: str, *, reason: Optional[str] = None) -> EmailAccount:
        """Stop campaign email from this account. Its queued sends go out from the
        campaign's other accounts; replies, manual replies and warmup carry on.
        ``reason`` (up to 200 characters) is kept in the audit log. Requires write scope."""
        body = {"reason": reason} if reason else {}
        result = await self._http.request("POST", f"/email-accounts/{account_id}/pause", json_body=body)
        return _make_email_account(_unwrap(result))

    async def resume_sending(self, account_id: str) -> EmailAccount:
        """Let campaigns send from a paused account again. Requires write scope."""
        result = await self._http.request("POST", f"/email-accounts/{account_id}/resume", json_body={})
        return _make_email_account(_unwrap(result))

    async def bulk_enable_warmup(
        self, account_ids: List[str], *, restart: bool = False, current_per_day: Optional[int] = None,
    ) -> BulkAccountsResult:
        """Async variant of ``EmailAccountsResource.bulk_enable_warmup``."""
        body: Dict[str, Any] = {"accountIds": account_ids}
        if restart:
            body["restart"] = True
        if current_per_day is not None:
            body["warmupCurrentPerDay"] = current_per_day
        return _make_bulk_result(await self._http.request("POST", "/email-accounts/warmup/enable", json_body=body))

    async def bulk_disable_warmup(self, account_ids: List[str]) -> BulkAccountsResult:
        """Disable warmup on up to 100 accounts. Requires write scope."""
        return _make_bulk_result(
            await self._http.request("POST", "/email-accounts/warmup/disable", json_body={"accountIds": account_ids})
        )

    async def bulk_pause_sending(self, account_ids: List[str], *, reason: Optional[str] = None) -> BulkAccountsResult:
        """Pause campaign sending on up to 100 accounts. ``reason`` (up to 200 characters) is
        kept in each account's audit entry. Requires write scope."""
        body: Dict[str, Any] = {"accountIds": account_ids}
        if reason:
            body["reason"] = reason
        return _make_bulk_result(await self._http.request("POST", "/email-accounts/pause", json_body=body))

    async def bulk_resume_sending(self, account_ids: List[str]) -> BulkAccountsResult:
        """Resume campaign sending on up to 100 accounts. Requires write scope."""
        return _make_bulk_result(
            await self._http.request("POST", "/email-accounts/resume", json_body={"accountIds": account_ids})
        )

    async def move(self, account_ids: List[str], target_workspace_id: str) -> Dict[str, Any]:
        """Move up to 100 accounts between an agency workspace and its client workspaces. Needs
        the ``admin`` and ``write`` scopes on a key of the agency workspace. Campaign assignments
        in the old workspace are removed, queued sends cancelled, tags dropped (``tags_dropped``
        names them) and warmup state travels with the account. Returns ``results`` (one per id,
        with ``ok``, ``code`` and ``error`` when refused), ``succeeded`` and ``failed``."""
        body = {"accountIds": account_ids, "targetWorkspaceId": target_workspace_id}
        result = await self._http.request("POST", "/email-accounts/move", json_body=body)
        data = _unwrap(result) if isinstance(result, dict) else {}
        return data if isinstance(data, dict) else {}

    async def recheck(self, account_id: str) -> Dict[str, Any]:
        """Check an account with a connection error again now (runs in the background;
        read the account a few seconds later). Once a minute per account. Requires write scope."""
        result = await self._http.request("POST", f"/email-accounts/{account_id}/recheck", json_body={})
        return _unwrap(result) if isinstance(result, dict) else {}

    async def health_bulk(self, account_ids: List[str]) -> Dict[str, Any]:
        """Async variant of ``EmailAccountsResource.health_bulk``."""
        result = await self._http.request("GET", "/email-accounts/health", params={"ids": ",".join(account_ids)})
        data = _unwrap(result) if isinstance(result, dict) else {}
        return data if isinstance(data, dict) else {}

    async def health(self, account_id: str) -> HealthPayload:
        """Deliverability and warmup health metrics.

        healthScore is None until 20 warmup sends are measured.
        """
        result = await self._http.request("GET", f"/email-accounts/{account_id}/health")
        data = _unwrap(result) if isinstance(result, dict) else {}
        return _make_health_payload(data if isinstance(data, dict) else {})

    async def warmup_detail(self, account_id: str) -> dict:
        """Warmup progress, pool stats, the account's last 20 warmup logs,
        ``last7_days`` (per-day sent, spam, received and rescued counts),
        ``warmup_resume`` (``day``, ``total_days``, ``step_back`` for a stopped
        account that warmed before, else None) and ``warmup_paused`` (warmup is
        on but paused for now; it restarts by itself)."""
        result = await self._http.request("GET", f"/email-accounts/{account_id}/warmup")
        return _unwrap(result) if isinstance(result, dict) else {}

    async def campaigns(self, account_id: str) -> List[Dict[str, Any]]:
        """Campaigns this account is assigned to (``id``, ``name``, ``status``), newest first."""
        result = await self._http.request("GET", f"/email-accounts/{account_id}/campaigns")
        data = _unwrap(result) if isinstance(result, dict) else []
        return data if isinstance(data, list) else []

    async def microsoft_oauth_start(self, login_hint: str | None = None) -> dict:
        """Begin connecting a Microsoft 365 or Outlook.com mailbox with Microsoft sign-in.

        Returns a dict with a 'url' key. Open that URL in a browser to finish.
        Requires write scope. 503 until Microsoft sign-in is on for the API.
        """
        params = {"loginHint": login_hint} if login_hint else None
        result = await self._http.request("POST", "/email-accounts/microsoft-oauth/start", params=params)
        return _unwrap(result) if isinstance(result, dict) else {}

    async def google_oauth_start(self) -> dict:
        """Begin connecting a Google Workspace account with Google sign-in.

        Workspace only: the domain's admin first trusts FoxReach in the Google
        Admin console. Personal Google accounts are refused at the callback;
        connect those with an app password via ``create``.

        Returns a dict with a 'url' key. Open that URL in a browser to complete
        the OAuth consent flow. Requires write scope.
        """
        result = await self._http.request("POST", "/email-accounts/google-oauth/start")
        return _unwrap(result) if isinstance(result, dict) else {}

    async def test_connection(self, email: Any, password: Any, smtp_host: Any, imap_host: Any, *, smtp_port: Any = None, imap_port: Any = None) -> Any:
        """Check SMTP and IMAP login for a mailbox without saving anything. The password goes to the mail provider only. Requires write scope."""
        body = {k: v for k, v in {"email": email, "password": password, "smtp_host": smtp_host, "imap_host": imap_host, "smtp_port": smtp_port, "imap_port": imap_port}.items() if v is not None}
        result = await self._http.request("POST", "/email-accounts/test", json_body=body)
        return _pa3_data(result)

    async def check_domain_auth(self, account_id: Any) -> Any:
        """Run a fresh SPF, DKIM and DMARC check for an account's sending domain. Requires write scope."""
        result = await self._http.request("POST", f"/email-accounts/{account_id}/domain-auth/check", json_body={})
        return _pa3_data(result)


def _pa3_data(result: Any) -> Any:
    if isinstance(result, dict) and "data" in result and "meta" not in result:
        return result["data"]
    return result
