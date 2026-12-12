import pytest
from memobase import AsyncMemoBaseClient, MemoBaseClient


@pytest.mark.asyncio
@pytest.mark.parametrize("client_type", [MemoBaseClient, AsyncMemoBaseClient])
@pytest.mark.parametrize(
    "prefix, version, expected_path",
    [
        ("", "api/v1", "/api/v1/healthcheck"),
        ("/memory", "api/v1", "/memory/api/v1/healthcheck"),
        ("/memory/", "/api/v1/", "/memory/api/v1/healthcheck"),
        ("/proxy/memory", "/v2/", "/proxy/memory/v2/healthcheck"),
    ],
)
async def test_project_url_keeps_path_prefix(
    client_type, prefix, version, expected_path
):
    sdk = client_type(
        api_key="test",
        project_url=f"https://example.org{prefix}",
        api_version=version,
    )
    try:
        request = sdk.client.build_request("GET", "/healthcheck")
        assert request.url.path == expected_path
    finally:
        if client_type is AsyncMemoBaseClient:
            await sdk.close()
        else:
            sdk.client.close()
