"""email_accounts.pause_sending / resume_sending call the B5 v1 routes and read
the pause fields back (MagicMock transport; the real HTTP layer snake-cases keys)."""

import os
import sys
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach.resources.email_accounts import EmailAccountsResource  # noqa: E402


def _acct(paused_at=None, reason=None):
    return {"data": {"id": "cea_1", "email": "a@x.test", "sending_paused_at": paused_at,
                     "sending_paused_reason": reason}}


def test_pause_sends_the_reason_and_returns_the_paused_account():
    http = MagicMock()
    http.request.return_value = _acct("2026-11-04T15:00:00+00:00", "bounces")
    acct = EmailAccountsResource(http).pause_sending("cea_1", reason="bounces")
    http.request.assert_called_once_with("POST", "/email-accounts/cea_1/pause", json_body={"reason": "bounces"})
    assert acct.sending_paused_at and acct.sending_paused_reason == "bounces"


def test_pause_without_a_reason_and_resume():
    http = MagicMock()
    http.request.return_value = _acct()
    res = EmailAccountsResource(http)
    res.pause_sending("cea_1")
    assert http.request.call_args.kwargs["json_body"] == {}
    acct = res.resume_sending("cea_1")
    assert http.request.call_args.args == ("POST", "/email-accounts/cea_1/resume")
    assert acct.sending_paused_at is None


def test_recheck_posts_to_the_recheck_route():
    http = MagicMock()
    http.request.return_value = {"data": {"queued": True, "account_id": "cea_1"}}
    out = EmailAccountsResource(http).recheck("cea_1")
    http.request.assert_called_once_with("POST", "/email-accounts/cea_1/recheck", json_body={})
    assert out["queued"] is True


def test_campaigns_reads_the_account_campaign_list():
    http = MagicMock()
    http.request.return_value = {"data": [{"id": "cmp_1", "name": "Q4", "status": "active"}]}
    out = EmailAccountsResource(http).campaigns("cea_1")
    http.request.assert_called_once_with("GET", "/email-accounts/cea_1/campaigns")
    assert out == [{"id": "cmp_1", "name": "Q4", "status": "active"}]


def test_account_carries_the_issue_in_plain_words():
    http = MagicMock()
    issue = {"kind": "admin_blocked", "severity": "error", "stopped": True, "fixer": "admin",
             "title": "Your Google Workspace admin is blocking access", "message": "m",
             "action": "copy_admin_steps", "action_label": "Copy steps for your admin",
             "technical": "Google rejected the refresh token: admin_policy_enforced"}
    http.request.return_value = {"data": {"id": "cea_1", "email": "a@x.test", "connection_status": "error",
                                          "last_error": issue["technical"], "issue": issue}}
    acct = EmailAccountsResource(http).get("cea_1")
    assert acct.issue["kind"] == "admin_blocked" and acct.last_error == issue["technical"]
