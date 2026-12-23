"""The SDK reads the names the API really sends (backend order_to_dict,
mailbox_to_dict and GET /leads/tags). It read others, so tag counts and order
totals were 0 and the platform, domain and mailboxes were empty.

Through the real client: the transport turns every key into snake_case before a
resource sees it, which a stubbed transport hides."""
import httpx
import pytest
import respx

from foxreach import FoxReach

API = "https://api.foxreach.io/api/v1"


@pytest.fixture
def client():
    with respx.mock(base_url=API) as api:
        fox = FoxReach(api_key="otr_test", base_url=API)
        fox.mocked = api
        yield fox


def test_tag_counts(client):
    client.mocked.get("/leads/tags").mock(return_value=httpx.Response(200, json={"data": [{"name": "hot", "leadCount": 7}]}))
    assert [(t.name, t.count) for t in client.leads.list_tags()] == [("hot", 7)]


def test_order_total_platform_and_mailboxes(client):
    box = {"id": "m1", "email": "a@x.com", "platform": "GOOGLE"}
    order = {"id": "o1", "status": "active", "oneTimeCents": 1620, "monthlyCents": 1350,
             "domains": [{"name": "x.com", "platform": "GOOGLE", "mailboxes": [box]},
                         {"name": "y.com", "platform": "MICROSOFT", "mailboxes": []}]}
    client.mocked.get("/managed-inboxes/orders/o1").mock(return_value=httpx.Response(200, json={"data": order}))
    got = client.managed_inboxes.get_order("o1")
    assert (got.total_cents, got.platform, got.mailboxes) == (2970, "GOOGLE, MICROSOFT", [box])


def test_mailbox_domain(client):
    items = [{"id": "m1", "email": "a@x.com", "domainName": "x.com", "orderId": "o1"}]
    client.mocked.get("/managed-inboxes/mailboxes").mock(return_value=httpx.Response(200, json={"data": {"items": items}}))
    assert client.managed_inboxes.list_mailboxes()[0].domain == "x.com"


def test_listed_thread_has_the_preview_the_api_sends(client):
    row = {"id": "r1", "fromEmail": "jane@acme.com", "bodyPreview": "Tuesday works", "isRead": False}
    meta = {"page": 1, "pageSize": 50, "total": 1, "totalPages": 1}
    client.mocked.get("/inbox/threads").mock(return_value=httpx.Response(200, json={"data": [row], "meta": meta}))
    got = client.inbox.list_threads().data[0]
    assert (got.body_preview, got.body, got.account_id) == ("Tuesday works", None, None)


def test_saved_search_total_under_both_names(client):
    row = {"id": "s1", "name": "CTOs", "kind": "people", "filters": {}, "lastRunAt": "2026-12-01T00:00:00+00:00",
           "lastTotal": 200, "alertEnabled": True, "createdAt": "2026-11-01T00:00:00+00:00"}
    client.mocked.get("/lead-finder/saved-searches").mock(return_value=httpx.Response(200, json={"data": {"savedSearches": [row]}}))
    got = client.lead_finder.list_saved_searches()[0]
    assert (got.last_total, got.last_count, got.kind, got.alert_enabled) == (200, 200, "people", True)
