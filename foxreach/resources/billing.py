from __future__ import annotations

from typing import Any, TYPE_CHECKING

from ..types import Subscription

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


def _make_subscription(result: Any) -> Subscription:
    data = result.get("data", result) if isinstance(result, dict) else {}
    data = data if isinstance(data, dict) else {}
    return Subscription(
        plan=data.get("plan", "free"),
        status=data.get("status", "active"),
        billing_interval=data.get("billing_interval"),
        current_period_end=data.get("current_period_end"),
        cancel_at_period_end=bool(data.get("cancel_at_period_end", False)),
        pending_plan=data.get("pending_plan"),
        pending_plan_effective_at=data.get("pending_plan_effective_at"),
        grace_ends_at=data.get("grace_ends_at"),
        lifetime_grant=bool(data.get("lifetime_grant", False)),
        lifetime_source=data.get("lifetime_source"),
        has_billing_account=bool(data.get("has_billing_account", False)),
        trial=data.get("trial"),
        usage=data.get("usage") or {},
    )


class BillingResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def subscription(self) -> Subscription:
        """The workspace's plan, subscription state, queued downgrade, trial and usage. Read only;
        never returns a Stripe id. Requires read scope."""
        return _make_subscription(self._http.request("GET", "/billing/subscription"))


class AsyncBillingResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def subscription(self) -> Subscription:
        """Async variant of ``BillingResource.subscription``."""
        return _make_subscription(await self._http.request("GET", "/billing/subscription"))
