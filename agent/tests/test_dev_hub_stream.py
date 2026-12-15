"""Central log streaming to the Pi-Hub ingest (feature-552).

Uses a fake ingest (a local websockets server) and no live service. The one real-ingest test is
marked ``integration`` and skips itself unless PI_HUB_LOG_URL is set.
"""
from __future__ import annotations

import asyncio
import dataclasses
import inspect
import json
import logging
import time

import pytest
import websockets
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from agent import dev_hub_settings, dev_hub_stream
from agent.stubs import require_not_live
from agent.routes_dev_hub_stream import router as dev_hub_stream_router
from tests.conftest import ADMIN_KEY

VALID_TOKEN = "test-ingest-token"
log = logging.getLogger("tests.stream")


# STUB STUB-1 | dep: Pi-Hub log ingest, first-frame token ([544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams) | debt: [1] Replace the fake Pi-Hub ingest in the streaming tests with the real [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams endpoint
#   stands in for: the ingest's WebSocket accept, first-frame token check and frame parsing (test fixture only)
#   contract: DEV-Hub description of [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams, and DR-0056
#   live: no. The fake exists only in this test module; production code never uses it.
#   remove when: [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams is live; run test_real_ingest_accepts_records against it and delete this fake
class FakeIngest:
    """Accepts a connection only when the first frame carries VALID_TOKEN. Keeps what it gets."""

    def __init__(self) -> None:
        self.connections = 0
        self.first_frames: list[dict] = []
        self.records: list[dict] = []
        self.server = None

    async def handler(self, ws):
        self.connections += 1
        try:
            first = json.loads(await ws.recv())
        except Exception:
            await ws.close(code=1002, reason="no first frame")
            return
        self.first_frames.append(first)
        if first.get("token") != VALID_TOKEN:
            await ws.close(code=1008, reason="bad token")
            return
        async for raw in ws:
            try:
                self.records.append(json.loads(raw))
            except Exception:
                pass

    async def start(self) -> str:
        require_not_live("STUB-1")  # stubs guard: refused in a live release unless approved
        self.server = await websockets.serve(self.handler, "127.0.0.1", 0)
        port = self.server.sockets[0].getsockname()[1]
        return f"ws://127.0.0.1:{port}/ws/logs"

    async def close(self) -> None:
        if self.server is not None:
            self.server.close()
            await self.server.wait_closed()


def configure(monkeypatch, **changes) -> None:
    """Swap the streaming module's config for one with `changes` (Config is frozen)."""
    monkeypatch.setattr(dev_hub_stream, "cfg", dataclasses.replace(dev_hub_stream.cfg, **changes))


async def wait_for(pred, timeout: float = 5.0) -> bool:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return True
        await asyncio.sleep(0.05)
    return False


@pytest.fixture
async def stream_env(db, monkeypatch):
    """A clean streaming state: DB-backed settings, no token, nothing queued, handler detached."""
    dev_hub_settings.set_db(db)
    configure(monkeypatch, pi_hub_log_url="")
    configure(monkeypatch, pi_hub_log_token="")
    monkeypatch.setenv("PI_HUB_LOG_STREAMING_ENABLED", "false")
    ingest = FakeIngest()
    yield ingest
    await dev_hub_stream.stop()
    await ingest.close()
    while not dev_hub_stream._queue.empty():
        dev_hub_stream._queue.get_nowait()


async def enable(db) -> None:
    await db.set_meta("dev_hub_stream_settings", json.dumps({"enabled": True}))


async def test_first_frame_is_token_and_url_has_no_token(stream_env, db, monkeypatch):
    url = await stream_env.start()
    configure(monkeypatch, pi_hub_log_url=url)
    configure(monkeypatch, pi_hub_log_token=VALID_TOKEN)
    await enable(db)

    await dev_hub_stream.start()
    log.warning("first record")
    assert await wait_for(lambda: stream_env.records), "no record reached the fake ingest"

    assert stream_env.first_frames[0] == {"token": VALID_TOKEN}
    assert "token" not in url and "?" not in url


async def test_records_carry_source_tag(stream_env, db, monkeypatch):
    url = await stream_env.start()
    configure(monkeypatch, pi_hub_log_url=url)
    configure(monkeypatch, pi_hub_log_token=VALID_TOKEN)
    await enable(db)

    await dev_hub_stream.start()
    log.warning("tagged record")
    assert await wait_for(lambda: stream_env.records)
    assert all(r["source"] == "pi-hub-agent" for r in stream_env.records)
    assert stream_env.records[0]["level"] == "WARNING"


async def test_rejected_token_stops_and_sends_nothing(stream_env, db, monkeypatch):
    url = await stream_env.start()
    configure(monkeypatch, pi_hub_log_url=url)
    configure(monkeypatch, pi_hub_log_token="wrong-token")
    await enable(db)

    await dev_hub_stream.start()
    task = dev_hub_stream._task
    await asyncio.wait_for(task, timeout=5)  # the loop returns; it does not retry
    log.warning("never sent")
    await asyncio.sleep(0.1)

    assert "rejected" in (dev_hub_stream._last_error or "")
    assert stream_env.records == []
    assert stream_env.connections == 1


async def test_streaming_off_opens_no_connection(stream_env, db, monkeypatch):
    url = await stream_env.start()
    configure(monkeypatch, pi_hub_log_url=url)
    configure(monkeypatch, pi_hub_log_token=VALID_TOKEN)
    await db.set_meta("dev_hub_stream_settings", json.dumps({"enabled": False}))

    await dev_hub_stream.apply_live_settings()
    await asyncio.sleep(0.1)

    assert not dev_hub_stream.is_running()
    assert stream_env.connections == 0


async def test_missing_token_opens_no_connection(stream_env, db, monkeypatch):
    url = await stream_env.start()
    configure(monkeypatch, pi_hub_log_url=url)
    configure(monkeypatch, pi_hub_log_token="")
    await enable(db)

    await dev_hub_stream.start()
    await asyncio.sleep(0.1)

    assert not dev_hub_stream.is_running()
    assert stream_env.connections == 0
    status = await dev_hub_stream.status()
    assert status["reason"] == "PI_HUB_LOG_TOKEN not set"
    assert status["token_set"] is False


async def test_status_never_returns_the_token(stream_env, db, monkeypatch):
    configure(monkeypatch, pi_hub_log_token=VALID_TOKEN)
    status = await dev_hub_stream.status()
    assert VALID_TOKEN not in json.dumps(status)
    assert status["token_set"] is True


def test_no_request_to_devhub_log_sources():
    # The agent must not provision or rotate tokens on DEV-Hub any more (criterion 6).
    assert "log-sources" not in inspect.getsource(dev_hub_stream)
    assert "/api/log-sources" not in inspect.getsource(dev_hub_stream)


async def test_settings_refuses_token_and_url_fields(db):
    dev_hub_settings.set_db(db)
    with pytest.raises(ValueError):
        await dev_hub_settings.update({"dev_hub_api_key": "x"})
    with pytest.raises(ValueError):
        await dev_hub_settings.update({"pi_hub_log_token": "x"})
    stored = await db.get_meta("dev_hub_stream_settings")
    assert not stored or "token" not in stored


async def test_put_with_token_field_is_422(db):
    dev_hub_settings.set_db(db)
    app = FastAPI()
    app.state.db = db
    app.include_router(dev_hub_stream_router)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://t") as c:
        r = await c.put(
            "/dev-hub-stream/settings",
            json={"dev_hub_api_key": "should-not-be-stored"},
            headers={"X-API-Key": ADMIN_KEY},
        )
    assert r.status_code == 422


async def test_unreachable_ingest_keeps_running_and_reports(stream_env, db, monkeypatch):
    configure(monkeypatch, pi_hub_log_url="ws://127.0.0.1:1/ws/logs")
    configure(monkeypatch, pi_hub_log_token=VALID_TOKEN)
    await enable(db)

    await dev_hub_stream.start()
    assert await wait_for(lambda: dev_hub_stream._last_error is not None)
    assert dev_hub_stream.is_running()  # backing off, not crashed


async def test_oversize_message_is_truncated(stream_env, db, monkeypatch):
    url = await stream_env.start()
    configure(monkeypatch, pi_hub_log_url=url)
    configure(monkeypatch, pi_hub_log_token=VALID_TOKEN)
    await enable(db)

    await dev_hub_stream.start()
    log.warning("x" * 20_000)
    assert await wait_for(lambda: stream_env.records)
    assert len(stream_env.records[0]["message"]) == 10_000


@pytest.mark.integration
async def test_real_ingest_accepts_records(monkeypatch):
    """Runs only against a live Pi-Hub ingest: set PI_HUB_LOG_URL and PI_HUB_LOG_TOKEN."""
    import os

    url = os.environ.get("PI_HUB_LOG_URL", "")
    token = os.environ.get("PI_HUB_LOG_TOKEN", "")
    if not url or not token:
        pytest.skip("PI_HUB_LOG_URL and PI_HUB_LOG_TOKEN not set: live ingest test skipped")
    configure(monkeypatch, pi_hub_log_url=url)
    configure(monkeypatch, pi_hub_log_token=token)
    await dev_hub_settings.get_all()
    await dev_hub_stream.start()
    try:
        await asyncio.sleep(2)
        assert dev_hub_stream._last_error is None
    finally:
        await dev_hub_stream.stop()


async def test_level_must_be_a_real_level(db):
    from agent.routes_dev_hub_stream import router as stream_router

    dev_hub_settings.set_db(db)
    app = FastAPI()
    app.state.db = db
    app.include_router(stream_router)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://t") as c:
        bad = await c.put("/dev-hub-stream/settings", json={"level": "bogus"}, headers={"X-API-Key": ADMIN_KEY})
        good = await c.put("/dev-hub-stream/settings", json={"level": "error"}, headers={"X-API-Key": ADMIN_KEY})
    assert bad.status_code == 422
    assert good.status_code == 200
    assert good.json()["level"] == "ERROR"


async def test_stale_devhub_values_are_dropped_not_written_back(db):
    dev_hub_settings.set_db(db)
    await db.set_meta("dev_hub_stream_settings", json.dumps(
        {"enabled": True, "dev_hub_url": "http://old", "dev_hub_api_key": "old-secret"}))
    await dev_hub_settings.update({"level": "ERROR"})
    stored = json.loads(await db.get_meta("dev_hub_stream_settings"))
    assert "dev_hub_api_key" not in stored
    assert "dev_hub_url" not in stored
    assert stored["level"] == "ERROR"
