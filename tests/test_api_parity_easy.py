"""Request shapes for the API parity batch 1 methods. MagicMock transport, no network."""

import os
import pytest
import sys
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach.resources.webhooks import WebhooksResource


def _http(payload):
    http = MagicMock()
    http.request.return_value = {"data": payload}
    return http


def test_webhooks_get_calls_get_webhooks_id():
    http = _http({"id": "wh_1", "url": "https://x.test"})
    hook = WebhooksResource(http).get("wh_1")
    call = http.request.call_args
    assert call.args[0] == "GET" and call.args[1] == "/webhooks/wh_1"
    assert hook.id == "wh_1" and hook.secret is None


def test_block_list_get_update_note_clear_shapes():
    from foxreach.resources.block_list import BlockListResource

    http = _http({"id": "ble_1", "kind": "email", "value": "a@b.test", "note": "n"})
    res = BlockListResource(http)
    assert res.get("ble_1").note == "n"
    assert http.request.call_args.args[:2] == ("GET", "/block-list/ble_1")
    res.update_note("ble_1", None)
    call = http.request.call_args
    assert call.args[:2] == ("PATCH", "/block-list/ble_1") and call.kwargs["json_body"] == {"note": None}
    http.request.return_value = {"data": {"deleted": 7}}
    assert res.clear(confirm=True) == 7
    call = http.request.call_args
    assert call.args[:2] == ("DELETE", "/block-list") and call.kwargs["params"] == {"confirm": "true"}


def test_lead_labels_get_calls_get_lead_labels_id():
    from foxreach.resources.lead_labels import LeadLabelsResource

    http = _http({"id": "ll_1", "name": "Hot", "color": "success", "meaning": "positive"})
    label = LeadLabelsResource(http).get("ll_1")
    assert http.request.call_args.args[:2] == ("GET", "/lead-labels/ll_1") and label.name == "Hot"


def test_workspace_member_calls_get_workspace_members_id():
    from foxreach.resources.workspace import WorkspaceResource

    http = _http({"id": "wsm_1", "role": "admin"})
    assert WorkspaceResource(http).member("wsm_1")["role"] == "admin"
    assert http.request.call_args.args[:2] == ("GET", "/workspace/members/wsm_1")


def test_email_accounts_bulk_methods_post_to_the_bulk_routes():
    from foxreach.resources.email_accounts import EmailAccountsResource

    http = _http({"results": [{"id": "a", "ok": True, "error": None}, {"id": "b", "ok": False, "error": "nope"}],
                  "succeeded": 1, "failed": 1})
    res = EmailAccountsResource(http)
    out = res.bulk_enable_warmup(["a", "b"], restart=True)
    assert http.request.call_args.args[:2] == ("POST", "/email-accounts/warmup/enable")
    assert http.request.call_args.kwargs["json_body"] == {"accountIds": ["a", "b"], "restart": True}
    assert out.succeeded == 1 and out.failed == 1 and out.results[1].error == "nope" and out.results[0].ok is True
    res.bulk_disable_warmup(["a"])
    assert http.request.call_args.args[:2] == ("POST", "/email-accounts/warmup/disable")
    res.bulk_pause_sending(["a"], reason="x")
    assert http.request.call_args.args[:2] == ("POST", "/email-accounts/pause")
    assert http.request.call_args.kwargs["json_body"] == {"accountIds": ["a"], "reason": "x"}
    res.bulk_resume_sending(["a"])
    assert http.request.call_args.args[:2] == ("POST", "/email-accounts/resume")


def test_email_accounts_health_bulk_gets_the_ids_route():
    from foxreach.resources.email_accounts import EmailAccountsResource

    http = _http({"accounts": [{"id": "a", "health_score": 90}], "notFound": ["b"]})
    out = EmailAccountsResource(http).health_bulk(["a", "b"])
    call = http.request.call_args
    assert call.args[:2] == ("GET", "/email-accounts/health") and call.kwargs["params"] == {"ids": "a,b"}
    assert out["accounts"][0]["id"] == "a"


def test_billing_subscription_gets_the_route_and_maps_fields():
    from foxreach.resources.billing import BillingResource

    http = _http({"plan": "growth", "status": "active", "billing_interval": "annual", "has_billing_account": True,
                  "usage": {"contacts": {"used": 1, "limit": 10}}})
    sub = BillingResource(http).subscription()
    assert http.request.call_args.args[:2] == ("GET", "/billing/subscription")
    assert sub.plan == "growth" and sub.billing_interval == "annual" and sub.has_billing_account is True
    assert sub.usage["contacts"]["limit"] == 10 and sub.trial is None


def test_campaigns_export_leads_requests_text_from_the_export_route():
    from foxreach.resources.campaigns import CampaignsResource

    http = MagicMock()
    http.request_text.return_value = "Email\na@b.test\n"
    out = CampaignsResource(http).export_leads("c1", status="replied", tags="x", tag_match="all")
    call = http.request_text.call_args
    assert call.args[:2] == ("GET", "/campaigns/c1/leads/export")
    assert call.kwargs["params"] == {"status": "replied", "search": None, "tags": "x", "tagMatch": "all"}
    assert out.startswith("Email")


def test_campaigns_list_lead_email_and_count():
    from foxreach.resources.campaigns import CampaignsResource

    http = MagicMock()
    http.request.return_value = {"data": {"total": 2, "active": 1, "byStatus": {"draft": 1, "active": 1}}}
    assert CampaignsResource(http).count()["total"] == 2
    assert http.request.call_args.args[:2] == ("GET", "/campaigns/count")
    from unittest.mock import patch

    with patch("foxreach.resources.campaigns._fetch_page") as fp:
        CampaignsResource(http).list(lead_email="a@b.test")
    assert fp.call_args.args[2]["leadEmail"] == "a@b.test"


def test_analytics_campaigns_sends_comma_joined_ids():
    from foxreach.resources.analytics import AnalyticsResource

    http = MagicMock()
    http.request.return_value = {"data": {"campaigns": [], "notFound": ["x"]}}
    out = AnalyticsResource(http).campaigns(["a", "b"])
    assert http.request.call_args.args[:2] == ("GET", "/analytics/campaigns")
    assert http.request.call_args.kwargs["params"] == {"ids": "a,b"}
    assert out["notFound"] == ["x"]


def test_inbox_unread_count_returns_the_number():
    from foxreach.resources.inbox import InboxResource

    http = MagicMock()
    http.request.return_value = {"data": {"unread": 7}}
    assert InboxResource(http).unread_count() == 7
    assert http.request.call_args.args[:2] == ("GET", "/inbox/unread-count")


def test_agency_team_methods_use_the_team_routes():
    from foxreach.resources.agency import AgencyResource

    http = MagicMock()
    http.request.return_value = {"data": {"id": "am1"}}
    a = AgencyResource(http)
    a.list_team()
    assert http.request.call_args.args[:2] == ("GET", "/agency/team")
    a.invite_team_member("x@y.test", role="manager", workspace_ids=["w1"])
    call = http.request.call_args
    assert call.args[:2] == ("POST", "/agency/team/invite")
    assert call.kwargs["json_body"] == {"email": "x@y.test", "role": "manager", "workspace_ids": ["w1"]}
    a.update_team_member("am1", role="member")
    assert http.request.call_args.args[:2] == ("PATCH", "/agency/team/am1")
    a.remove_team_member("am1")
    assert http.request.call_args.args[:2] == ("DELETE", "/agency/team/am1")


def test_workspaces_create_and_delete_requests():
    from foxreach.resources.workspaces import WorkspacesResource

    http = MagicMock()
    http.request.return_value = {"data": {"id": "w1"}}
    w = WorkspacesResource(http)
    assert w.create("Acme")["id"] == "w1"
    assert http.request.call_args.args[:2] == ("POST", "/workspaces")
    assert http.request.call_args.kwargs["json_body"] == {"name": "Acme"}
    w.delete("w1", confirm=True)
    assert http.request.call_args.args[:2] == ("DELETE", "/workspaces/w1")
    assert http.request.call_args.kwargs["params"] == {"confirm": "true"}
    with pytest.raises(TypeError):
        w.delete("w1")


def test_events_get_requests_the_event_by_id():
    from foxreach.resources.events import EventsResource

    http = MagicMock()
    http.request.return_value = {"data": {"id": "e1", "type": "lead.created"}}
    assert EventsResource(http).get("e1")["type"] == "lead.created"
    assert http.request.call_args.args[:2] == ("GET", "/events/e1")
