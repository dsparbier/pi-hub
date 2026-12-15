"""Probe function and loop (feature-145, plan T4-T9, T16).

Local fake HTTP servers only (aiohttp test server on 127.0.0.1). The live probe at the end is
marked ``integration`` and skipped unless PROBE_LIVE_URL is set.
"""
from __future__ import annotations

import asyncio
import os
import socket

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from agent import probes as pr


def _closed_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


async def _slow(_req):
    await asyncio.sleep(2)
    return web.Response(text="late")


@pytest.fixture
async def site():
    app = web.Application()
    app.router.add_route("*", "/ok", lambda r: web.Response(status=200))
    app.router.add_route("*", "/err", lambda r: web.Response(status=503))
    app.router.add_route("*", "/missing", lambda r: web.Response(status=404))
    app.router.add_route("*", "/slow", _slow)
    server = TestServer(app, host="127.0.0.1")
    await server.start_server()
    yield server
    await server.close()


def _t(site, path, sid="t"):
    return {"id": sid, "url": str(site.make_url(path))}


async def test_probe_online_records_latency_and_code(site):
    async with aiohttp.ClientSession() as s:
        row = await pr.probe_one(s, _t(site, "/ok"), timeout_s=5)
    assert row["status"] == "online"
    assert row["http_status"] == 200
    assert isinstance(row["latency_ms"], int) and row["latency_ms"] >= 0


async def test_probe_4xx_counts_as_online_like_the_browser_probe(site):
    async with aiohttp.ClientSession() as s:
        row = await pr.probe_one(s, _t(site, "/missing"), timeout_s=5)
    assert row["status"] == "online"
    assert row["http_status"] == 404


async def test_probe_5xx_is_offline_with_code_kept(site):
    async with aiohttp.ClientSession() as s:
        row = await pr.probe_one(s, _t(site, "/err"), timeout_s=5)
    assert row["status"] == "offline"
    assert row["http_status"] == 503


async def test_probe_refused_connection_is_offline_not_raised():
    target = {"id": "closed", "url": f"http://127.0.0.1:{_closed_port()}/"}
    async with aiohttp.ClientSession() as s:
        row = await pr.probe_one(s, target, timeout_s=2)
    assert row["status"] == "offline"
    assert row["latency_ms"] is None and row["http_status"] is None


async def test_probe_timeout_is_recorded_as_timeout(site):
    async with aiohttp.ClientSession() as s:
        row = await pr.probe_one(s, _t(site, "/slow"), timeout_s=0.2)
    assert row["status"] == "timeout"


async def test_probe_unexpected_error_is_recorded_not_raised():
    class Boom:
        def head(self, *a, **k):
            raise RuntimeError("boom")

    row = await pr.probe_one(Boom(), {"id": "x", "url": "http://x/"}, timeout_s=1)
    assert row["status"] == "offline"


async def test_one_bad_target_does_not_stop_others(db, site):
    targets = [{"id": "dead", "url": f"http://127.0.0.1:{_closed_port()}/"}, _t(site, "/ok", "alive")]
    loop = pr.ProbeLoop(db, targets, interval_s=60, timeout_s=2, concurrency=2)
    rows = await loop.run_once()
    by_id = {r["service_id"]: r["status"] for r in rows}
    assert by_id == {"dead": "offline", "alive": "online"}
    stored = {r["service_id"]: r["status"] for r in await pr.latest_status(db)}
    assert stored == by_id


async def test_loop_runs_passes_at_interval_and_stops_cleanly(db, site):
    loop = pr.ProbeLoop(db, [_t(site, "/ok", "alive")], interval_s=0.05, timeout_s=2, concurrency=1)
    loop.start()
    await asyncio.sleep(0.3)
    await loop.stop()
    passes = await db.scalar("SELECT COUNT(*) FROM service_probes WHERE service_id='alive'")
    assert passes >= 2
    assert loop._task is None


class _Resp:
    status = 200


class _CM:
    def __init__(self, tracker):
        self._t = tracker

    async def __aenter__(self):
        self._t["in_flight"] += 1
        self._t["peak"] = max(self._t["peak"], self._t["in_flight"])
        await asyncio.sleep(0.05)
        self._t["in_flight"] -= 1
        return _Resp()

    async def __aexit__(self, *exc):
        return False


class _FakeSession:
    def __init__(self, tracker):
        self._t = tracker

    def head(self, url, **kw):
        return _CM(self._t)

    async def close(self):
        return None


async def test_concurrency_cap_is_respected(db):
    tracker = {"in_flight": 0, "peak": 0}
    targets = [{"id": f"s{i}", "url": "http://fake/"} for i in range(8)]
    loop = pr.ProbeLoop(db, targets, interval_s=60, timeout_s=2, concurrency=2,
                        session_factory=lambda: _FakeSession(tracker))
    rows = await loop.run_once()
    assert len(rows) == 8
    assert tracker["peak"] == 2


async def test_loop_survives_a_failed_pass(db):
    calls = {"n": 0}

    async def flaky_run_once():
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("first pass fails")
        return []

    loop = pr.ProbeLoop(db, [], interval_s=0.01, timeout_s=1, concurrency=1)
    loop.run_once = flaky_run_once  # type: ignore[method-assign]
    loop.start()
    await asyncio.sleep(0.1)
    await loop.stop()
    assert calls["n"] >= 2


@pytest.mark.integration
@pytest.mark.skipif(not os.environ.get("PROBE_LIVE_URL"), reason="set PROBE_LIVE_URL to run")
async def test_live_probe_of_configured_url():
    async with aiohttp.ClientSession() as s:
        row = await pr.probe_one(s, {"id": "live", "url": os.environ["PROBE_LIVE_URL"]}, timeout_s=6)
    assert row["status"] in ("online", "offline", "timeout")
