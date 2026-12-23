"""campaigns.get_approval / request_approval / decide_approval and
agency.set_client_copy_approval call the copy approval routes."""
import asyncio
import os
import sys
from unittest.mock import AsyncMock, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach.resources.agency import AgencyResource  # noqa: E402
from foxreach.resources.campaigns import AsyncCampaignsResource, CampaignsResource  # noqa: E402

STATE = {"data": {"required": True, "status": "pending", "up_to_date": False, "decided_by": "Sam", "decided_at": None, "note": None}}


def test_get_approval_reads_the_state():
    http = MagicMock()
    http.request.return_value = STATE
    out = CampaignsResource(http).get_approval("c1")
    http.request.assert_called_once_with("GET", "/campaigns/c1/approval")
    assert out["status"] == "pending" and out["required"] is True


def test_request_approval_posts_the_request_route():
    http = MagicMock()
    http.request.return_value = STATE
    CampaignsResource(http).request_approval("c1")
    http.request.assert_called_once_with("POST", "/campaigns/c1/approval/request")


def test_decide_approval_sends_decision_and_note_only_when_given():
    http = MagicMock()
    http.request.return_value = STATE
    r = CampaignsResource(http)
    r.decide_approval("c1", "approved")
    r.decide_approval("c1", "changes_requested", note="Shorter")
    assert [c.kwargs["json_body"] for c in http.request.call_args_list] == [
        {"decision": "approved"}, {"decision": "changes_requested", "note": "Shorter"},
    ]
    assert http.request.call_args.args == ("POST", "/campaigns/c1/approval")


def test_decide_approval_sends_copy_hash_when_given():
    http = MagicMock()
    http.request.return_value = STATE
    CampaignsResource(http).decide_approval("c1", "approved", copy_hash="abc")
    assert http.request.call_args.kwargs["json_body"] == {"decision": "approved", "copyHash": "abc"}


def test_async_decide_approval():
    http = MagicMock()
    http.request = AsyncMock(return_value=STATE)
    asyncio.run(AsyncCampaignsResource(http).decide_approval("c1", "approved"))
    http.request.assert_called_once_with("POST", "/campaigns/c1/approval", json_body={"decision": "approved"})


def test_set_client_copy_approval_patches_the_client():
    http = MagicMock()
    http.request.return_value = {"data": {"id": "ws_1", "requireCopyApproval": True}}
    AgencyResource(http).set_client_copy_approval("ws_1", True)
    http.request.assert_called_once_with("PATCH", "/agency/clients/ws_1", json_body={"requireCopyApproval": True})
