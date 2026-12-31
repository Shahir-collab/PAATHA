import pytest


@pytest.mark.asyncio
async def test_health_check(api_client):
    res = await api_client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_root(api_client):
    res = await api_client.get("/")
    assert res.status_code == 200
    assert res.json()["status"] == "running"
