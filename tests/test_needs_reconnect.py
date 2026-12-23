"""EmailAccount.needs_reconnect is read from the v1 response (MagicMock
transport; the real HTTP layer snake-cases needsReconnect)."""

import os
import sys
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach.resources.email_accounts import EmailAccountsResource  # noqa: E402


def test_needs_reconnect_is_read():
    http = MagicMock()
    http.request.return_value = {"data": {"id": "cea_1", "email": "a@x.test", "needs_reconnect": True}}
    assert EmailAccountsResource(http).get("cea_1").needs_reconnect is True


def test_needs_reconnect_defaults_to_false():
    http = MagicMock()
    http.request.return_value = {"data": {"id": "cea_1", "email": "a@x.test"}}
    assert EmailAccountsResource(http).get("cea_1").needs_reconnect is False
