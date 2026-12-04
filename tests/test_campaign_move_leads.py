"""campaigns.move_leads calls POST /campaigns/{id}/leads/move (B6)."""
import os
import sys
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach.resources.campaigns import CampaignsResource  # noqa: E402


def test_move_leads_posts_target_and_ids():
    http = MagicMock()
    http.request.return_value = {"data": {"moved": 2, "already_in_target": 0, "blocked": 1, "not_in_source": 0}}
    out = CampaignsResource(http).move_leads("c1", "c2", ["l1", "l2", "l3"])
    http.request.assert_called_once_with(
        "POST", "/campaigns/c1/leads/move", json_body={"to_campaign_id": "c2", "lead_ids": ["l1", "l2", "l3"]})
    assert out["moved"] == 2 and out["blocked"] == 1
