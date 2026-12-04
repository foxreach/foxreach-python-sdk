import sys, os
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach import FoxReach
from foxreach.resources.notifications import NotificationsResource


def _res(response=None):
    http = MagicMock()
    http.request.return_value = response if response is not None else {"data": {}}
    return NotificationsResource(http), http


def test_list_sends_get_with_camel_case_params_and_drops_unset():
    r, http = _res()
    r.list(page=2, page_size=10, unread=True)
    c = http.request.call_args
    assert c.args[:2] == ("GET", "/notifications")
    assert c.kwargs["params"] == {"page": 2, "pageSize": 10, "unread": True}
    r.list()
    assert http.request.call_args.kwargs["params"] == {}


def test_category_filter_accepts_a_list_and_counts_hit_their_path():
    r, http = _res()
    r.list(category=["replies", "billing"])
    assert http.request.call_args.kwargs["params"] == {"category": "replies,billing"}
    r.category_counts(unread=True)
    c = http.request.call_args
    assert c.args[:2] == ("GET", "/notifications/category-counts") and c.kwargs["params"] == {"unread": True}


def test_unread_count_and_mark_calls_hit_the_right_paths():
    r, http = _res()
    r.unread_count()
    assert http.request.call_args.args[:2] == ("GET", "/notifications/unread-count")
    r.mark_read("abc")
    assert http.request.call_args.args[:2] == ("POST", "/notifications/abc/read")
    r.mark_all_read()
    assert http.request.call_args.args[:2] == ("POST", "/notifications/read-all")
    assert http.request.call_args.kwargs["params"] is None
    r.mark_all_read(category=["billing", "replies"])
    assert http.request.call_args.kwargs["params"] == {"category": "billing,replies"}


def test_the_client_exposes_notifications():
    assert isinstance(FoxReach(api_key="otr_test").notifications, NotificationsResource)
