"""Request shapes for the API parity batch 3 methods. MagicMock transport, no network."""

import asyncio
import os
import sys
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def _http(payload):
    http = MagicMock()
    http.request.return_value = {"data": payload}
    return http


def test_leads_bulk_assign_sends_owner_and_selection():
    from foxreach.resources.leads import LeadsResource

    http = _http({"id": "j1", "type": "lead_bulk", "status": "completed"})
    LeadsResource(http).bulk_assign("u1", lead_ids=["l1", "l2"])
    assert http.request.call_args.args[:2] == ("POST", "/leads/bulk/assign")
    assert http.request.call_args.kwargs["json_body"] == {"leadIds": ["l1", "l2"], "ownerUserId": "u1"}
    LeadsResource(http).bulk_assign(None, filter={"status": "active"})
    assert http.request.call_args.kwargs["json_body"] == {"filter": {"status": "active"}, "ownerUserId": None}
    with pytest.raises(ValueError):
        LeadsResource(http).bulk_assign("u1")


def test_leads_bulk_assign_async():
    from foxreach.resources.leads import AsyncLeadsResource

    http = MagicMock()
    http.request = AsyncMock(return_value={"data": {"id": "j1", "type": "lead_bulk", "status": "completed"}})
    job = asyncio.run(AsyncLeadsResource(http).bulk_assign("u1", lead_ids=["l1"]))
    assert job.id == "j1"
    assert http.request.call_args.args[:2] == ("POST", "/leads/bulk/assign")
    assert http.request.call_args.kwargs["json_body"] == {"leadIds": ["l1"], "ownerUserId": "u1"}


def test_leads_list_owner_filter_and_lead_owner_field():
    from foxreach.resources.leads import LeadsResource

    http = MagicMock()
    http.request_paginated.return_value = ([{"id": "l1", "email": "a@b.com", "owner_user_id": "u1"}], {"page": 1, "page_size": 50, "total": 1})
    page = LeadsResource(http).list(owner_user_id="u1")
    assert http.request_paginated.call_args.kwargs["params"]["ownerUserId"] == "u1"
    assert page.data[0].owner_user_id == "u1"


def test_lead_lists_requests():
    from foxreach.resources.lead_lists import LeadListsResource

    http = _http({"id": "t1", "name": "warm"})
    res = LeadListsResource(http)
    res.create("Warm", color="#112233")
    assert http.request.call_args.args[:2] == ("POST", "/lead-lists")
    assert http.request.call_args.kwargs["json_body"] == {"name": "Warm", "color": "#112233"}
    res.update("t1", name="hot")
    assert http.request.call_args.args[:2] == ("PATCH", "/lead-lists/t1")
    assert http.request.call_args.kwargs["json_body"] == {"name": "hot"}
    res.delete("t1")
    assert http.request.call_args.args[:2] == ("DELETE", "/lead-lists/t1")
    res.add_leads("t1", lead_ids=["l1"])
    assert http.request.call_args.args[:2] == ("POST", "/lead-lists/t1/leads")
    assert http.request.call_args.kwargs["json_body"] == {"leadIds": ["l1"]}
    res.remove_leads("t1", filter={"status": "active"})
    assert http.request.call_args.args[:2] == ("POST", "/lead-lists/t1/leads/remove")
    assert http.request.call_args.kwargs["json_body"] == {"filter": {"status": "active"}}
    res.verification_stats("t1")
    assert http.request.call_args.args[:2] == ("GET", "/lead-lists/t1/verification-stats")
    http.request_paginated.return_value = ([{"id": "t1"}], {"page": 1, "page_size": 50, "total": 1})
    res.list(search="w", counts=True)
    assert http.request_paginated.call_args.args[0] == "/lead-lists"
    assert http.request_paginated.call_args.kwargs["params"]["counts"] == "true"


def test_client_exposes_lead_lists():
    from foxreach import FoxReach

    assert FoxReach(api_key="otr_x").lead_lists is not None


def test_leads_merge_posts_both_ids():
    from foxreach.resources.leads import LeadsResource

    http = _http({"status": "merged", "moved": {"campaignLeads": 1}})
    out = LeadsResource(http).merge("p1", "s1")
    assert http.request.call_args.args[:2] == ("POST", "/leads/merge")
    assert http.request.call_args.kwargs["json_body"] == {"primaryLeadId": "p1", "secondaryLeadId": "s1"}
    assert out["status"] == "merged"


def test_email_accounts_move_posts_ids_and_target():
    from foxreach.resources.email_accounts import EmailAccountsResource

    http = _http({"results": [{"id": "a1", "ok": True}], "succeeded": 1, "failed": 0})
    out = EmailAccountsResource(http).move(["a1"], "ws2")
    assert http.request.call_args.args[:2] == ("POST", "/email-accounts/move")
    assert http.request.call_args.kwargs["json_body"] == {"accountIds": ["a1"], "targetWorkspaceId": "ws2"}
    assert out["succeeded"] == 1
