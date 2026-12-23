"""leads.list and leads.export send tagMatch only when given (2026-11-25)."""
import asyncio
import os
import sys
from unittest.mock import AsyncMock, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach.resources.leads import AsyncLeadsResource, LeadsResource
from foxreach import LeadCreate


def _http(value):
    http = MagicMock()
    http.request.return_value = value
    return http


def test_list_sends_tags_and_tag_match():
    http = MagicMock()
    http.request_paginated.return_value = ([], {"total": 0, "page": 1, "pageSize": 50, "totalPages": 0})
    LeadsResource(http).list(tags="nov,oct", tag_match="all")
    assert http.request_paginated.call_args.args[0] == "/leads"
    params = http.request_paginated.call_args.kwargs["params"]
    assert params["tags"] == "nov,oct"
    assert params["tagMatch"] == "all"


def test_export_sends_tag_match_only_when_given():
    http = _http({"data": {"id": "j1", "type": "lead_export", "status": "pending"}})
    r = LeadsResource(http)
    r.export(tags="q4", tag_match="any")
    http.request.assert_called_with("POST", "/leads/export", json_body={"tags": "q4", "tagMatch": "any"})
    r.export(tags="q4")
    http.request.assert_called_with("POST", "/leads/export", json_body={"tags": "q4"})


def test_campaign_list_leads_sends_tags_and_tag_match():
    from foxreach.resources.campaigns import CampaignsResource
    http = _http({"data": [], "meta": {}})
    CampaignsResource(http).list_leads("cmp_1", tags="11 OT,16 Nov", tag_match="any")
    assert http.request.call_args.args[:2] == ("GET", "/campaigns/cmp_1/leads")
    params = http.request.call_args.kwargs["params"]
    assert params["tags"] == "11 OT,16 Nov" and params["tagMatch"] == "any"
    CampaignsResource(http).list_leads("cmp_1")
    assert "tags" not in http.request.call_args.kwargs["params"]


def test_export_sends_every_filter_and_list_sends_label_match():
    http = _http({"data": {"id": "j1", "type": "lead_export", "status": "pending"}})
    LeadsResource(http).export(status="active", interest_status="interested", label_id="l1,l2", label_match="all")
    http.request.assert_called_with("POST", "/leads/export", json_body={
        "status": "active", "interestStatus": "interested", "labelId": "l1,l2", "labelMatch": "all"})
    http2 = MagicMock()
    http2.request_paginated.return_value = ([], {"total": 0, "page": 1, "pageSize": 50, "totalPages": 0})
    LeadsResource(http2).list(label_id="l1,l2", label_match="all")
    assert http2.request_paginated.call_args.kwargs["params"]["labelMatch"] == "all"


def test_export_sends_the_owner():
    http = _http({"data": {"id": "j1", "type": "lead_export", "status": "pending"}})
    LeadsResource(http).export(owner_user_id="unassigned")
    http.request.assert_called_with("POST", "/leads/export", json_body={"ownerUserId": "unassigned"})


def test_export_sends_the_pipeline_stage():
    http = _http({"data": {"id": "j1", "type": "lead_export", "status": "pending"}})
    LeadsResource(http).export(pipeline_stage_id="st1")
    http.request.assert_called_with("POST", "/leads/export", json_body={"pipelineStageId": "st1"})
    async_http = MagicMock()
    async_http.request = AsyncMock(return_value={"data": {"id": "j1", "type": "lead_export", "status": "pending"}})
    asyncio.run(AsyncLeadsResource(async_http).export(pipeline_stage_id="none"))
    async_http.request.assert_called_with("POST", "/leads/export", json_body={"pipelineStageId": "none"})


def test_async_export_sends_the_owner():
    http = MagicMock()
    http.request = AsyncMock(return_value={"data": {"id": "j1", "type": "lead_export", "status": "pending"}})
    asyncio.run(AsyncLeadsResource(http).export(owner_user_id="u1"))
    http.request.assert_called_with("POST", "/leads/export", json_body={"ownerUserId": "u1"})


def test_bulk_import_sends_the_existing_lead_flags_only_when_set():
    http = _http({"data": {"created": 1, "taggedExisting": 2, "filledExisting": 1, "leftExisting": 4}})
    r = LeadsResource(http)
    out = r.bulk_import([LeadCreate(email="a@x.io")], tag_existing=True, fill_blank_fields=True)
    body = http.request.call_args.kwargs["json_body"]
    assert body["tagExisting"] is True and body["fillBlankFields"] is True
    assert (out.tagged_existing, out.filled_existing, out.left_existing) == (2, 1, 4)
    r.bulk_import([LeadCreate(email="a@x.io")])
    body = http.request.call_args.kwargs["json_body"]
    assert "tagExisting" not in body and "fillBlankFields" not in body
