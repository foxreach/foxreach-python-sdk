"""T7: the import counters, read from a real HTTP response. The client turns every
key to snake_case first, so a parser that reads camelCase sees nothing."""
import asyncio

import httpx
import respx

from foxreach import AsyncFoxReach, FoxReach, LeadCreate

BODY = {"data": {
    "created": 1, "restored": 0, "duplicates": 7, "errors": 1, "blocked": 1,
    "duplicateEmails": ["d@x.io"], "blockedEmails": ["b@x.io"], "errorDetails": [{"email": "e", "error": "bad"}],
    "taggedExisting": 4, "filledExisting": 2, "leftExisting": 3,
}}


def _check(result):
    assert (result.tagged_existing, result.filled_existing, result.left_existing) == (4, 2, 3)
    assert result.created == 1 and result.duplicates == 7
    assert result.duplicate_emails == ["d@x.io"] and result.blocked_emails == ["b@x.io"]


@respx.mock
def test_bulk_import_counts_existing_leads():
    respx.post(url__regex=r".*/leads/import$").mock(return_value=httpx.Response(200, json=BODY))
    _check(FoxReach(api_key="otr_x").leads.bulk_import([LeadCreate(email="a@x.io")], tag_existing=True))


@respx.mock
def test_async_bulk_import_counts_existing_leads():
    respx.post(url__regex=r".*/leads/import$").mock(return_value=httpx.Response(200, json=BODY))

    async def go():
        async with AsyncFoxReach(api_key="otr_x") as client:
            return await client.leads.bulk_import([LeadCreate(email="a@x.io")], tag_existing=True)
    _check(asyncio.run(go()))
