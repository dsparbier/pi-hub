"""Managed keys through real routes and the WebSocket (feature-510, acceptance 2, 3, 4, 10)."""
import asyncio

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from agent import client_keys
from agent.collector import Collector
from agent.db import Database
from agent.routes_containers_ctl import router as containers_ctl_router
from agent.routes_containers_ro import router as containers_router
from agent.routes_keys import router as keys_router
from agent.routes_host import router as host_router
from tests.conftest import FakeDocker
from tests.test_ws_auth import WS_CLOSE_AUTH


@pytest.mark.asyncio
async def test_managed_read_key_reads_and_is_refused_on_admin_route(app, client):
    db = app.state.db
    key = await client_keys.create(db, name="reader", tier="read", rate_per_min=600)
    h = {"X-API-Key": key["value"]}
    assert (await client.get("/api/containers", headers=h)).status_code == 200
    r = await client.post("/api/containers/abc123/start", headers=h)
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_managed_admin_key_passes_admin_route(app, client):
    db = app.state.db
    key = await client_keys.create(db, name="op", tier="admin", rate_per_min=600)
    r = await client.post("/api/containers/abc123/start", headers={"X-API-Key": key["value"]})
    assert r.status_code not in (401, 403)


@pytest.mark.asyncio
async def test_revoked_managed_key_is_401_on_read_route(app, client):
    db = app.state.db
    key = await client_keys.create(db, name="gone", tier="read", rate_per_min=600)
    await client_keys.revoke(db, key["id"])
    r = await client.get("/api/host/info", headers={"X-API-Key": key["value"]})
    assert r.status_code == 401


@pytest.fixture
def ws_app():
    a = FastAPI()
    a.state.db = Database(":memory:")
    asyncio.run(a.state.db.connect())
    a.state.docker = FakeDocker()
    a.state.collector = Collector(a.state.db, a.state.docker)
    a.include_router(containers_router)
    a.include_router(keys_router)
    return a


def _managed(app, tier):
    return asyncio.run(client_keys.create(app.state.db, name=f"ws-{tier}", tier=tier, rate_per_min=600))


def test_ws_accepts_managed_key_of_either_tier_via_frame(ws_app):
    with TestClient(ws_app) as c:
        for tier in ("read", "admin"):
            key = _managed(ws_app, tier)
            with c.websocket_connect("/api/containers/abc123/logs/stream") as ws:
                ws.send_json({"type": "auth", "key": key["value"]})
                first = ws.receive_json()
                assert first["type"] == "log" and "line one" in first["text"]


def test_ws_header_managed_key_no_first_frame(ws_app):
    with TestClient(ws_app) as c:
        key = _managed(ws_app, "read")
        with c.websocket_connect("/api/containers/abc123/logs/stream",
                                 headers={"X-API-Key": key["value"]}) as ws:
            first = ws.receive_json()
            assert first["type"] == "log" and "line one" in first["text"]


def test_ws_revoked_managed_key_closes_4401(ws_app):
    with TestClient(ws_app) as c:
        key = _managed(ws_app, "admin")
        asyncio.run(client_keys.revoke(ws_app.state.db, key["id"]))
        with c.websocket_connect("/api/containers/abc123/logs/stream") as ws:
            ws.send_json({"type": "auth", "key": key["value"]})
            with pytest.raises(WebSocketDisconnect) as ei:
                ws.receive_json()
    assert ei.value.code == WS_CLOSE_AUTH
