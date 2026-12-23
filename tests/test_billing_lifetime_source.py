from foxreach.resources.billing import _make_subscription


def test_lifetime_source_is_read_after_snake_casing():
    sub = _make_subscription({"data": {"plan": "ltd_growth", "lifetime_grant": True, "lifetime_source": "appsumo"}})
    assert sub.lifetime_grant is True
    assert sub.lifetime_source == "appsumo"


def test_lifetime_source_defaults_to_none():
    assert _make_subscription({"data": {"plan": "free"}}).lifetime_source is None
