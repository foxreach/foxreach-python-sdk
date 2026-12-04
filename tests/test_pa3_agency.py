import sys, os
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach.resources.agency import AgencyResource


def test_overview_calls_get_agency_overview():
    http = MagicMock()
    http.request.return_value = {"data": {"ok": True}}
    http.request_text.return_value = "csv"
    r = AgencyResource(http)
    r.overview()
    call = (http.request_text if False else http.request).call_args
    assert call.args[0] == "GET"
    assert call.args[1] == "/agency/overview"


def test_list_clients_calls_get_agency_clients():
    http = MagicMock()
    http.request.return_value = {"data": {"ok": True}}
    http.request_text.return_value = "csv"
    r = AgencyResource(http)
    r.list_clients()
    call = (http.request_text if False else http.request).call_args
    assert call.args[0] == "GET"
    assert call.args[1] == "/agency/clients"


def test_create_client_calls_post_agency_clients():
    http = MagicMock()
    http.request.return_value = {"data": {"ok": True}}
    http.request_text.return_value = "csv"
    r = AgencyResource(http)
    r.create_client("name_v")
    call = (http.request_text if False else http.request).call_args
    assert call.args[0] == "POST"
    assert call.args[1] == "/agency/clients"


def test_rename_client_calls_patch_agency_clients_id_1():
    http = MagicMock()
    http.request.return_value = {"data": {"ok": True}}
    http.request_text.return_value = "csv"
    r = AgencyResource(http)
    r.rename_client("id_1", "name_v")
    call = (http.request_text if False else http.request).call_args
    assert call.args[0] == "PATCH"
    assert call.args[1] == "/agency/clients/id_1"


def test_delete_client_calls_delete_agency_clients_id_1():
    http = MagicMock()
    http.request.return_value = {"data": {"ok": True}}
    http.request_text.return_value = "csv"
    r = AgencyResource(http)
    r.delete_client("id_1")
    call = (http.request_text if False else http.request).call_args
    assert call.args[0] == "DELETE"
    assert call.args[1] == "/agency/clients/id_1"


def test_get_branding_calls_get_agency_branding():
    http = MagicMock()
    http.request.return_value = {"data": {"ok": True}}
    http.request_text.return_value = "csv"
    r = AgencyResource(http)
    r.get_branding()
    call = (http.request_text if False else http.request).call_args
    assert call.args[0] == "GET"
    assert call.args[1] == "/agency/branding"


def test_update_branding_calls_put_agency_branding():
    http = MagicMock()
    http.request.return_value = {"data": {"ok": True}}
    http.request_text.return_value = "csv"
    r = AgencyResource(http)
    r.update_branding()
    call = (http.request_text if False else http.request).call_args
    assert call.args[0] == "PUT"
    assert call.args[1] == "/agency/branding"


def _team_http():
    http = MagicMock()
    http.request.return_value = {"data": {"ok": True}}
    return http


def test_list_team_calls_get_agency_team():
    http = _team_http()
    AgencyResource(http).list_team()
    assert http.request.call_args.args == ("GET", "/agency/team")


def test_list_team_invites_calls_get_agency_team_invites():
    http = _team_http()
    AgencyResource(http).list_team_invites()
    assert http.request.call_args.args == ("GET", "/agency/team/invites")


def test_invite_team_member_posts_agency_team_invite():
    http = _team_http()
    AgencyResource(http).invite_team_member("a@b.co", role="manager", workspace_ids=["ws_1"])
    call = http.request.call_args
    assert call.args == ("POST", "/agency/team/invite")
    assert call.kwargs["json_body"] == {"email": "a@b.co", "role": "manager", "workspace_ids": ["ws_1"]}


def test_update_team_member_patches_and_drops_unset_fields():
    http = _team_http()
    AgencyResource(http).update_team_member("id_1", role="member")
    call = http.request.call_args
    assert call.args == ("PATCH", "/agency/team/id_1")
    assert call.kwargs["json_body"] == {"role": "member"}


def test_remove_team_member_deletes_agency_team_id():
    http = _team_http()
    AgencyResource(http).remove_team_member("id_1")
    assert http.request.call_args.args == ("DELETE", "/agency/team/id_1")


def test_cancel_team_invite_sends_email_query():
    http = _team_http()
    AgencyResource(http).cancel_team_invite("a@b.co")
    call = http.request.call_args
    assert call.args == ("DELETE", "/agency/team/invites")
    assert call.kwargs["params"] == {"email": "a@b.co"}


def test_list_inbox_calls_get_agency_inbox_with_filters():
    http = MagicMock()
    http.request_paginated.return_value = (
        [{"id": "r1", "workspace_id": "ws_1", "category": "interested"}],
        {"page": 2, "page_size": 10, "total": 11, "total_pages": 2},
    )
    page = AgencyResource(http).list_inbox(page=2, page_size=10, workspace_id="ws_1", category="interested", unread=True)
    call = http.request_paginated.call_args
    assert call.args == ("/agency/inbox",)
    assert call.kwargs["params"] == {"page": 2, "pageSize": 10, "workspaceId": "ws_1", "category": "interested", "unread": True}
    assert page.data[0]["id"] == "r1"
    assert page.meta.total == 11
    assert not page.has_next_page()


def test_list_inbox_async_calls_get_agency_inbox():
    import asyncio
    from unittest.mock import AsyncMock
    from foxreach.resources.agency import AsyncAgencyResource

    http = MagicMock()
    http.request_paginated = AsyncMock(return_value=([], {"page": 1, "page_size": 25, "total": 0, "total_pages": 0}))
    asyncio.run(AsyncAgencyResource(http).list_inbox())
    call = http.request_paginated.call_args
    assert call.args == ("/agency/inbox",)
    assert call.kwargs["params"] == {"page": 1, "pageSize": 25, "workspaceId": None, "category": None, "unread": None}
