"""Cursor pagination in the SDK: list(cursor="") starts it, auto_paging_iter
follows meta.next_cursor until it is None (MagicMock transport; the real HTTP
layer snake-cases meta keys before they reach _build_meta)."""

import os
import sys
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach.resources.jobs import JobsResource  # noqa: E402
from foxreach.resources.leads import LeadsResource  # noqa: E402


def _job(i):
    return {"id": f"j{i}", "type": "lead_import", "status": "completed", "createdAt": "2026-11-04T09:00:00"}


def test_auto_paging_iter_follows_next_cursor_to_the_end():
    http = MagicMock()
    http.request_paginated.side_effect = [
        ([_job(1), _job(2)], {"page_size": 2, "next_cursor": "c2"}),
        ([_job(3)], {"page_size": 2, "next_cursor": None}),
    ]
    first = JobsResource(http).list(page_size=2, cursor="")
    assert first.meta.cursor_mode and first.has_next_page()
    ids = [j.id for j in first.auto_paging_iter()]
    assert ids == ["j1", "j2", "j3"]
    calls = [c[1]["params"] for c in http.request_paginated.call_args_list]
    assert calls[0]["cursor"] == "" and calls[1]["cursor"] == "c2"
    assert "page" not in calls[1] or calls[1]["page"] == 1  # cursor mode never advances page


def test_page_mode_still_advances_page():
    http = MagicMock()
    http.request_paginated.side_effect = [
        ([_job(1)], {"page": 1, "page_size": 1, "total": 2, "total_pages": 2}),
        ([_job(2)], {"page": 2, "page_size": 1, "total": 2, "total_pages": 2}),
    ]
    first = JobsResource(http).list(page_size=1)
    assert not first.meta.cursor_mode
    assert [j.id for j in first.auto_paging_iter()] == ["j1", "j2"]
    assert http.request_paginated.call_args_list[1][1]["params"]["page"] == 2


def test_leads_list_passes_cursor():
    http = MagicMock()
    http.request_paginated.return_value = ([], {"page_size": 50, "next_cursor": None})
    page = LeadsResource(http).list(cursor="")
    assert http.request_paginated.call_args[1]["params"]["cursor"] == ""
    assert page.meta.cursor_mode and not page.has_next_page()
