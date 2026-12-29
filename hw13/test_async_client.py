import asyncio
import async_client

def test_concurrency_limit(monkeypatch):
    active = 0
    peak = 0

    async def fake_api(request_id):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        try:
            await asyncio.sleep(0.01)
            return {"id": request_id}
        finally:
            active -= 1

    monkeypatch.setattr(async_client, "fake_api", fake_api)
    asyncio.run(async_client.main())
    assert 0 < peak <= 5

def test_retry(monkeypatch):
    attempts = 0
    async def fake_api(request_id):
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ConnectionError("Server error")

        return {"id": request_id}

    monkeypatch.setattr(async_client, "fake_api", fake_api)
    result, retries = asyncio.run(async_client.fetch_with_retry(1))
    assert result == {"id": 1}
    assert attempts == 3
    assert retries == 2