import json

import httpx
import respx

from foxreach import FoxReach

BASE = "https://api.foxreach.io/api/v1"


def _client():
    return FoxReach(api_key="otr_test")


def _body(route):
    return json.loads(route.calls.last.request.content)


@respx.mock
def test_list_parses_defined_and_discovered_fields():
    respx.get(f"{BASE}/lead-fields").mock(return_value=httpx.Response(200, json={"data": [
        {"id": "f1", "key": "Industry", "type": "select", "options": ["SaaS"], "position": 1, "defined": True, "leadCount": 4},
        {"id": None, "key": "signal", "type": "text", "options": [], "position": None, "defined": False, "leadCount": 2},
    ]}))
    fields = _client().lead_fields.list()
    assert [(f.key, f.type, f.defined, f.lead_count) for f in fields] == [("Industry", "select", True, 4), ("signal", "text", False, 2)]
    assert fields[0].options == ["SaaS"]


@respx.mock
def test_create_update_delete_requests():
    create = respx.post(f"{BASE}/lead-fields").mock(return_value=httpx.Response(201, json={"data": {"id": "f1", "key": "Deal size", "type": "number"}}))
    # the key is URL-encoded in the path: spaces and slashes survive
    update = respx.patch(f"{BASE}/lead-fields/Deal%20size%2Fusd").mock(return_value=httpx.Response(200, json={"data": {"id": "f1", "key": "Deal"}}))
    delete = respx.delete(f"{BASE}/lead-fields/Deal").mock(return_value=httpx.Response(200, json={"data": {"leadsUpdated": 7}}))
    c = _client()
    assert c.lead_fields.create("Deal size", type="number").type == "number"
    assert _body(create) == {"key": "Deal size", "type": "number"}
    assert c.lead_fields.update("Deal size/usd", new_key="Deal").key == "Deal"
    assert _body(update) == {"key": "Deal"}
    assert c.lead_fields.delete("Deal") == 7 and delete.called
