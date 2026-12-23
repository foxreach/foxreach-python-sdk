"""T6: warmup keywords the API ignores warn and name the call that works."""
import asyncio
import warnings
from unittest.mock import AsyncMock, MagicMock

import pytest

from foxreach import EmailAccountCreate, EmailAccountUpdate
from foxreach.resources.email_accounts import AsyncEmailAccountsResource, EmailAccountsResource

LOGIN = dict(email="a@b.co", password="p", smtp_host="s", smtp_port=587, imap_host="i", imap_port=993)


def _http():
    http = MagicMock()
    http.request.return_value = {"data": {"id": "acc_1", "email": "a@b.co"}}
    return http


@pytest.mark.parametrize("field, value, use", [
    ("warmup_enabled", True, "enable_warmup"),
    ("warmup_daily_limit", 20, "EmailAccountUpdate(warmup_daily_limit="),
    ("warmup_ramp_up_days", 30, "workspace.update_defaults(warmup_ramp_up_days="),
])
def test_create_warns_and_does_not_send_the_field(field, value, use):
    http = _http()
    with pytest.warns(FutureWarning) as seen:
        data = EmailAccountCreate(**LOGIN, **{field: value})
    assert len(seen) == 1 and field in str(seen[0].message) and use in str(seen[0].message)
    assert seen[0].filename == __file__  # points at the caller's line
    EmailAccountsResource(http).create(data)
    assert http.request.call_args[1]["json_body"] == {**LOGIN, "provider": "other"}


def test_update_warns_about_ramp_up_days_only():
    http = _http()
    with pytest.warns(FutureWarning, match="warmup_ramp_up_days"):
        data = EmailAccountUpdate(warmup_enabled=True, warmup_daily_limit=20, warmup_ramp_up_days=30, is_active=True)
    EmailAccountsResource(http).update("acc_1", data)
    assert http.request.call_args[1]["json_body"] == {
        "warmup_enabled": True, "warmup_daily_limit": 20, "is_active": True}


def test_async_create_sends_the_same_body():
    http = MagicMock()
    http.request = AsyncMock(return_value={"data": {"id": "acc_1", "email": "a@b.co"}})
    with pytest.warns(FutureWarning):
        data = EmailAccountCreate(**LOGIN, warmup_enabled=True)
    asyncio.run(AsyncEmailAccountsResource(http).create(data))
    assert "warmup_enabled" not in http.request.call_args[1]["json_body"]


def test_what_the_api_does_anyway_is_silent():
    """A new account starts with warmup off, so asking for that is not a mistake."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        EmailAccountCreate(**LOGIN)
        EmailAccountCreate(**LOGIN, warmup_enabled=False)
        EmailAccountUpdate(warmup_enabled=False)
