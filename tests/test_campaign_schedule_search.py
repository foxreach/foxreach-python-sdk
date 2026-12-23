"""Campaign schedule fields on create/update and the name search on list (QA 18 Dec). MagicMock transport, no network."""

import os
import sys
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def test_update_sends_the_window_minutes_and_days():
    from foxreach._http import _keys_to_camel
    from foxreach.resources.campaigns import CampaignsResource
    from foxreach.types import CampaignUpdate

    http = MagicMock()
    http.request.return_value = {"data": {"id": "c1", "name": "x"}}
    CampaignsResource(http).update("c1", CampaignUpdate(
        sending_days=[0, 6], sending_start_hour=8, sending_start_minute=30, sending_end_minute=15,
    ))
    assert http.request.call_args.args[:2] == ("PATCH", "/campaigns/c1")
    assert _keys_to_camel(http.request.call_args.kwargs["json_body"]) == {
        "sendingDays": [0, 6], "sendingStartHour": 8, "sendingStartMinute": 30, "sendingEndMinute": 15,
    }


def test_create_accepts_the_window_minutes():
    from foxreach.types import CampaignCreate

    c = CampaignCreate(name="x", sending_start_minute=5, sending_end_minute=55)
    assert (c.sending_start_minute, c.sending_end_minute) == (5, 55)


def test_list_passes_search():
    from foxreach.resources.campaigns import CampaignsResource

    http = MagicMock()
    http.request_paginated.return_value = ([], {"page": 1, "page_size": 50, "total": 0, "total_pages": 1})
    CampaignsResource(http).list(search="SaaS")
    assert http.request_paginated.call_args.args == ("/campaigns",)
    assert http.request_paginated.call_args.kwargs["params"]["search"] == "SaaS"
    CampaignsResource(http).list()
    assert http.request_paginated.call_args.kwargs["params"]["search"] is None  # the HTTP layer drops None
