from types import SimpleNamespace

import httpx
import pytest
from memobase import AsyncUser, User


@pytest.mark.asyncio
@pytest.mark.parametrize("use_async", [False, True])
@pytest.mark.parametrize("threshold", [None, 0.0, 0.5])
async def test_context_preserves_explicit_similarity_threshold(use_async, threshold):
    def handle(request):
        name = "event_similarity_threshold"
        if threshold is None:
            assert name not in request.url.params
        else:
            assert float(request.url.params[name]) == threshold
        return httpx.Response(
            200, json={"errno": 0, "errmsg": "", "data": {"context": "event"}}
        )

    connection = {
        "transport": httpx.MockTransport(handle),
        "base_url": "https://example.org/api/v1",
    }
    options = {
        "chats": [{"role": "user", "content": "What happened last week?"}],
        "event_similarity_threshold": threshold,
    }
    if use_async:
        async with httpx.AsyncClient(**connection) as client:
            user = AsyncUser("test", SimpleNamespace(client=client))
            assert await user.context(**options) == "event"
    else:
        with httpx.Client(**connection) as client:
            user = User("test", SimpleNamespace(client=client))
            assert user.context(**options) == "event"
