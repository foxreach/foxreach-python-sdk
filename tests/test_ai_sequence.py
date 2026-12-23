"""sequences.write_with_ai: request shape and parsing (MagicMock transport)."""

import os
import sys
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from foxreach import AiSequenceRequest  # noqa: E402
from foxreach.resources.campaigns import SequencesResource  # noqa: E402


def test_write_with_ai_posts_the_brief_and_parses_the_job():
    http = MagicMock()
    http.request.return_value = {"data": {
        "job_id": "j1", "campaign_id": "c1", "status": "pending", "steps": None,
        "credits_used": 0, "error": None, "error_code": None,
    }}
    job = SequencesResource(http).write_with_ai("c1", AiSequenceRequest(audience="Dentists", steps=4))
    http.request.assert_called_once_with(
        "POST", "/campaigns/c1/sequences/ai-write",
        json_body={"audience": "Dentists", "steps": 4, "replace": False},
    )
    assert (job.job_id, job.campaign_id, job.status, job.credits_used) == ("j1", "c1", "pending", 0)


def test_write_with_ai_without_a_brief_uses_the_defaults():
    http = MagicMock()
    http.request.return_value = {"data": {"job_id": "j2", "campaign_id": "c1", "status": "pending"}}
    SequencesResource(http).write_with_ai("c1")
    assert http.request.call_args[1]["json_body"] == {"steps": 3, "replace": False}
