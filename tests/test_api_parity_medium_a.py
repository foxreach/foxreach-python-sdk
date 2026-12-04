"""Request shapes for the API parity batch 2 methods. MagicMock transport, no network."""

import os
import sys
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def _http(payload):
    http = MagicMock()
    http.request.return_value = {"data": payload}
    return http


def test_events_summary_requests_pass_the_window_only_when_given():
    from foxreach.resources.events import EventsResource

    http = _http({"events": {"total": 0, "byType": {}}})
    assert EventsResource(http).summary()["events"]["total"] == 0
    assert http.request.call_args.args[:2] == ("GET", "/events/summary")
    assert http.request.call_args.kwargs["params"] == {}
    EventsResource(http).summary_by_date(start_date="2026-12-01T00:00:00Z", end_date="2026-12-03T00:00:00Z")
    assert http.request.call_args.args[:2] == ("GET", "/events/summary-by-date")
    assert http.request.call_args.kwargs["params"] == {"startDate": "2026-12-01T00:00:00Z", "endDate": "2026-12-03T00:00:00Z"}


def test_verification_get_requests_the_address_without_a_body():
    from foxreach.resources.verification import VerificationResource

    http = _http({"email": "a@b.com", "quality": "good"})
    assert VerificationResource(http).get("a@b.com")["quality"] == "good"
    assert http.request.call_args.args[:2] == ("GET", "/verification/a@b.com")


def test_campaigns_sending_status_requests_the_route():
    from foxreach.resources.campaigns import CampaignsResource

    http = _http({"canSendNow": True, "blockingReasons": []})
    assert CampaignsResource(http).sending_status("c1")["canSendNow"] is True
    assert http.request.call_args.args[:2] == ("GET", "/campaigns/c1/sending-status")


def test_campaign_export_and_import_requests():
    from foxreach.resources.campaigns import CampaignsResource

    http = _http({"id": "c2", "name": "Copy", "status": "draft"})
    res = CampaignsResource(http)
    res.export("c1")
    assert http.request.call_args.args[:2] == ("POST", "/campaigns/c1/export")
    doc = {"format": "foxreach.campaign", "version": 1, "campaign": {"name": "X"}}
    created = res.import_campaign(doc, name="New")
    call = http.request.call_args
    assert call.args[:2] == ("POST", "/campaigns/import")
    assert call.kwargs["json_body"] == doc and call.kwargs["params"] == {"name": "New"}
    assert created.id == "c2"
    res.import_campaign(doc)
    assert http.request.call_args.kwargs["params"] is None


def test_tags_requests():
    from foxreach.resources.tags import TagsResource

    http = _http({"id": "t1", "assigned": 2, "matched": 2, "not_found": []})
    tags = TagsResource(http)
    tags.create("VIP", "lead", color="#112233")
    assert http.request.call_args.args[:2] == ("POST", "/tags")
    assert http.request.call_args.kwargs["json_body"] == {"name": "VIP", "type": "lead", "color": "#112233"}
    tags.update("t1", name="New")
    assert http.request.call_args.args[:2] == ("PATCH", "/tags/t1")
    assert http.request.call_args.kwargs["json_body"] == {"name": "New"}
    tags.delete("t1")
    assert http.request.call_args.args[:2] == ("DELETE", "/tags/t1")
    out = tags.assign(["t1"], "campaign", ["c1", "c2"])
    assert http.request.call_args.args[:2] == ("POST", "/tags/toggle")
    assert http.request.call_args.kwargs["json_body"] == {"tagIds": ["t1"], "resourceType": "campaign", "resourceIds": ["c1", "c2"], "assign": True}
    assert out["assigned"] == 2
    tags.unassign(["t1"], "lead", ["l1"])
    assert http.request.call_args.kwargs["json_body"]["assign"] is False


def test_tags_list_and_mappings_send_the_filters():
    from foxreach.resources.tags import TagsResource

    http = MagicMock()
    http.request_paginated.return_value = ([], {"page": 1, "page_size": 50, "total": 0, "total_pages": 1})
    tags = TagsResource(http)
    tags.list(type="lead", counts=True)
    path, = http.request_paginated.call_args.args
    assert path == "/tags"
    params = http.request_paginated.call_args.kwargs["params"]
    assert params["type"] == "lead" and params["counts"] == "true"
    tags.mappings("lead", resource_ids=["l1", "l2"])
    params = http.request_paginated.call_args.kwargs["params"]
    assert http.request_paginated.call_args.args == ("/tags/mappings",)
    assert params["resourceType"] == "lead" and params["resourceIds"] == "l1,l2"


def test_campaign_and_account_lists_pass_tag_id_only_when_set():
    from foxreach.resources.campaigns import CampaignsResource
    from foxreach.resources.email_accounts import EmailAccountsResource

    for resource, path in ((CampaignsResource, "/campaigns"), (EmailAccountsResource, "/email-accounts")):
        http = MagicMock()
        http.request_paginated.return_value = ([], {"page": 1, "page_size": 50, "total": 0, "total_pages": 1})
        res = resource(http)
        res.list(tag_id="t1")
        assert http.request_paginated.call_args.args == (path,)
        assert http.request_paginated.call_args.kwargs["params"]["tagId"] == "t1"


def test_lead_labels_test_posts_the_reply():
    from foxreach.resources.lead_labels import LeadLabelsResource

    http = _http({"category": "interested", "credits_charged": 1})
    out = LeadLabelsResource(http).test("send pricing", subject="Re: hi")
    assert http.request.call_args.args[:2] == ("POST", "/lead-labels/test")
    assert http.request.call_args.kwargs["json_body"] == {"body": "send pricing", "subject": "Re: hi"}
    assert out["category"] == "interested"
