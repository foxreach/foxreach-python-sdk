"""CRM pipeline resource: exact requests at the HTTP transport (respx), so the
asserted query strings and JSON bodies are what reaches the API after the
snake_case -> camelCase conversion.

Contract: GET/POST/PATCH/DELETE /crm/stages, PUT /crm/stages/order,
GET /crm/pipeline, GET/POST/PATCH/DELETE /crm/tasks, PATCH /leads/{id} with
pipelineStageId, dealValue, dealCurrency, ownerUserId, nextFollowUpAt.
"""

import json
import os
import sys

import httpx
import pytest
import respx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach import AsyncFoxReach, FoxReach, LeadStageChangedPayload  # noqa: E402
from foxreach.types import LeadUpdate  # noqa: E402

BASE = "https://api.test.io/api/v1"
STAGE = {
    "id": "s1", "name": "Qualified", "color": "brand", "kind": "open", "position": 2,
    "leadCount": 3, "totalValue": 1500.0, "valueByCurrency": {"USD": 1000.0, "EUR": 500.0}, "createdAt": "2026-12-09T00:00:00Z", "updatedAt": "2026-12-09T00:00:00Z",
}
LEAD = {"id": "l1", "email": "jane@acme.com", "pipelineStageId": "s1", "dealValue": 1200.5,
        "dealCurrency": "EUR", "stageUpdatedAt": "2026-12-09T10:00:00Z", "nextFollowUpAt": None, "ownerUserId": "u1"}
TASK = {"id": "t1", "leadId": "l1", "title": "Call back", "dueAt": "2026-12-12T09:00:00Z", "completedAt": None,
        "completed": False, "assignedUserId": None, "createdByUserId": "u1",
        "lead": {"id": "l1", "email": "jane@acme.com", "firstName": "Jane"}}


def _client() -> FoxReach:
    return FoxReach(api_key="otr_test", base_url=BASE, max_retries=0)


def _aclient() -> AsyncFoxReach:
    return AsyncFoxReach(api_key="otr_test", base_url=BASE, max_retries=0)


def _body(route) -> dict:
    return json.loads(route.calls.last.request.content)


def _query(route) -> dict:
    return dict(route.calls.last.request.url.params)


@respx.mock
def test_stages_list_parses_stages():
    respx.get(f"{BASE}/crm/stages").mock(return_value=httpx.Response(200, json={"data": [STAGE]}))
    stages = _client().crm.stages.list()
    assert stages[0].name == "Qualified"
    assert stages[0].lead_count == 3 and stages[0].total_value == 1500.0 and stages[0].kind == "open"
    # Currency codes are data: they must keep their case through the snake_case conversion.
    assert stages[0].value_by_currency == {"USD": 1000.0, "EUR": 500.0}


@respx.mock
def test_stage_writes_send_camel_case_bodies():
    create = respx.post(f"{BASE}/crm/stages").mock(return_value=httpx.Response(201, json={"data": STAGE}))
    patch = respx.patch(f"{BASE}/crm/stages/s1").mock(return_value=httpx.Response(200, json={"data": STAGE}))
    order = respx.put(f"{BASE}/crm/stages/order").mock(return_value=httpx.Response(200, json={"data": [STAGE]}))
    c = _client()
    c.crm.stages.create("Demo", color="info", kind="open")
    c.crm.stages.update("s1", kind="won")
    c.crm.stages.reorder(["s2", "s1"])
    assert _body(create) == {"name": "Demo", "color": "info", "kind": "open"}
    assert _body(patch) == {"kind": "won"}
    assert _body(order) == {"stageIds": ["s2", "s1"]}


@respx.mock
def test_stage_delete_sends_move_to_stage_id_only_when_given():
    route = respx.delete(f"{BASE}/crm/stages/s1").mock(return_value=httpx.Response(204))
    c = _client()
    c.crm.stages.delete("s1", move_to_stage_id="s2")
    assert _query(route) == {"moveToStageId": "s2"}
    c.crm.stages.delete("s1")
    assert _query(route) == {}


@respx.mock
def test_pipeline_sends_filters_and_parses_board():
    board = {"data": {"stages": [{**STAGE, "leads": [LEAD]}],
                      "summary": {"totalDeals": 1, "openCount": 1, "openValue": 1200.5, "wonCount": 0, "wonValue": 0,
                                  "lostCount": 0, "lostValue": 0, "unstagedCount": 4, "openTasksCount": 2,
                                  "openValueByCurrency": {"EUR": 1200.5}, "wonValueByCurrency": {},
                                  "lostValueByCurrency": {"USD": 10.0}}}}
    route = respx.get(f"{BASE}/crm/pipeline").mock(return_value=httpx.Response(200, json=board))
    p = _client().crm.pipeline(search="acme", owner_user_id="u1", interest_status="interested", limit_per_stage=25)
    assert _query(route) == {"search": "acme", "ownerUserId": "u1", "interestStatus": "interested", "limitPerStage": "25"}
    assert p.stages[0].leads[0].deal_value == 1200.5
    assert p.stages[0].leads[0].pipeline_stage_id == "s1"
    assert p.summary.unstaged_count == 4 and p.summary.open_tasks_count == 2
    assert p.summary.open_value_by_currency == {"EUR": 1200.5} and p.summary.lost_value_by_currency == {"USD": 10.0}
    assert p.stages[0].value_by_currency == {"USD": 1000.0, "EUR": 500.0}


@respx.mock
def test_tasks_crud():
    lst = respx.get(f"{BASE}/crm/tasks").mock(return_value=httpx.Response(200, json={"data": [TASK]}))
    create = respx.post(f"{BASE}/crm/tasks").mock(return_value=httpx.Response(201, json={"data": TASK}))
    patch = respx.patch(f"{BASE}/crm/tasks/t1").mock(return_value=httpx.Response(200, json={"data": TASK}))
    delete = respx.delete(f"{BASE}/crm/tasks/t1").mock(return_value=httpx.Response(204))
    c = _client()
    tasks = c.crm.tasks.list(lead_id="l1", status="overdue", limit=10)
    assert _query(lst) == {"leadId": "l1", "status": "overdue", "limit": "10"}
    assert tasks[0].lead_id == "l1" and tasks[0].lead["first_name"] == "Jane"
    c.crm.tasks.create("l1", "Call back", due_at="2026-12-12T09:00:00Z")
    assert _body(create) == {"leadId": "l1", "title": "Call back", "dueAt": "2026-12-12T09:00:00Z"}
    c.crm.tasks.update("t1", due_at=None)
    assert _body(patch) == {"dueAt": None}
    c.crm.tasks.complete("t1")
    assert _body(patch) == {"completed": True}
    c.crm.tasks.delete("t1")
    assert delete.called


@respx.mock
def test_move_lead_and_update_lead_send_null_to_clear():
    route = respx.patch(f"{BASE}/leads/l1").mock(return_value=httpx.Response(200, json={"data": LEAD}))
    c = _client()
    lead = c.crm.move_lead("l1", None)
    assert _body(route) == {"pipelineStageId": None}
    assert lead.deal_currency == "EUR" and lead.stage_updated_at == "2026-12-09T10:00:00Z"
    c.crm.update_lead("l1", deal_value=99.5, deal_currency="USD", owner_user_id=None)
    assert _body(route) == {"dealValue": 99.5, "dealCurrency": "USD", "ownerUserId": None}


@respx.mock
def test_leads_update_and_list_carry_crm_fields():
    patch = respx.patch(f"{BASE}/leads/l1").mock(return_value=httpx.Response(200, json={"data": LEAD}))
    lst = respx.get(f"{BASE}/leads").mock(return_value=httpx.Response(
        200, json={"data": [LEAD], "meta": {"total": 1, "page": 1, "pageSize": 50, "totalPages": 1}}))
    c = _client()
    c.leads.update("l1", LeadUpdate(pipeline_stage_id="s1", deal_value=10.0, next_follow_up_at="2026-12-15T10:00:00Z"))
    assert _body(patch) == {"pipelineStageId": "s1", "dealValue": 10.0, "nextFollowUpAt": "2026-12-15T10:00:00Z"}
    page = c.leads.list(pipeline_stage_id="none", owner_user_id="unassigned")
    assert _query(lst) == {"page": "1", "pageSize": "50", "pipelineStageId": "none", "ownerUserId": "unassigned"}
    assert page.data[0].pipeline_stage_id == "s1"


@respx.mock
@pytest.mark.asyncio
async def test_async_crm_routes():
    stages = respx.get(f"{BASE}/crm/stages").mock(return_value=httpx.Response(200, json={"data": [STAGE]}))
    task = respx.post(f"{BASE}/crm/tasks").mock(return_value=httpx.Response(201, json={"data": TASK}))
    lst = respx.get(f"{BASE}/leads").mock(return_value=httpx.Response(
        200, json={"data": [], "meta": {"total": 0, "page": 1, "pageSize": 50, "totalPages": 0}}))
    c = _aclient()
    assert (await c.crm.stages.list())[0].id == "s1"
    await c.crm.tasks.create("l1", "Call", assigned_user_id="u2")
    assert _body(task) == {"leadId": "l1", "title": "Call", "assignedUserId": "u2"}
    await c.leads.list(pipeline_stage_id="s1")
    assert _query(lst)["pipelineStageId"] == "s1"
    assert stages.called


def test_lead_stage_changed_payload_from_camel_case():
    p = LeadStageChangedPayload.from_payload({
        "leadId": "l1", "email": "jane@acme.com", "previousStageId": None, "previousStageName": None,
        "stageId": "s1", "stageName": "New", "stageKind": "open", "dealValue": None, "dealCurrency": None,
        "ownerUserId": None, "actor": "system", "reason": "auto_interested",
    })
    assert p.lead_id == "l1" and p.stage_name == "New" and p.reason == "auto_interested"


def _paged(request):
    page = int(request.url.params.get("page", 1))
    return httpx.Response(200, json={
        "data": [{**TASK, "id": f"t{page}"}], "meta": {"page": page, "pageSize": 1, "total": 3, "totalPages": 3}})


@respx.mock
def test_task_pages():
    route = respx.get(f"{BASE}/crm/tasks").mock(side_effect=_paged)
    c = _client()
    assert [t.id for t in c.crm.tasks.list(page=2, limit=1)] == ["t2"]
    first = c.crm.tasks.list_page(status="open", limit=1)
    assert first.meta.total == 3 and first.meta.total_pages == 3
    assert [t.id for t in first.auto_paging_iter()] == ["t1", "t2", "t3"]
    assert dict(route.calls.last.request.url.params) == {"status": "open", "limit": "1", "page": "3"}


@respx.mock
@pytest.mark.asyncio
async def test_task_pages_async():
    respx.get(f"{BASE}/crm/tasks").mock(side_effect=_paged)
    c = AsyncFoxReach(api_key="otr_test", base_url=BASE)
    assert [t.id for t in await c.crm.tasks.list(page=3, limit=1)] == ["t3"]
    first = await c.crm.tasks.list_page(limit=1)
    assert [t.id async for t in first.auto_paging_iter()] == ["t1", "t2", "t3"]
