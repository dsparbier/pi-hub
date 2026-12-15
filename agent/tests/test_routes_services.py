"""/api/services/* routes (feature-145, plan T10 (status when off), T12, T13)."""
from __future__ import annotations

import time
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from agent import probes as pr
from agent.routes_services import router
from tests.conftest import ADMIN_KEY, READ_KEY


def _make_app(db, probes):
    a = FastAPI()
    a.state.db = db
    a.state.probes = probes
    a.include_router(router)
    return a


@pytest.fixture
async def svc_client(db):
    app = _make_app(db, probes=SimpleNamespace())  # a loop object is present: probing is on
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://t") as c:
        yield c


async def test_status_requires_a_read_key(svc_client):
    r = await svc_client.get("/api/services/status")
    assert r.status_code == 401


async def test_status_returns_latest_per_service(db, svc_client):
    now = int(time.time())
    await pr.insert_results(db, [
        {"ts": now - 60, "service_id": "nginx", "status": "online", "latency_ms": 3, "http_status": 200},
        {"ts": now, "service_id": "nginx", "status": "offline", "latency_ms": None, "http_status": 503},
    ])
    r = await svc_client.get("/api/services/status", headers={"X-API-Key": READ_KEY})
    assert r.status_code == 200
    body = r.json()
    assert body["enabled"] is True
    assert len(body["services"]) == 1
    assert body["services"][0]["status"] == "offline"
    assert body["services"][0]["ts"] == now


async def test_status_reports_disabled_when_no_loop(db):
    app = _make_app(db, probes=None)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://t") as c:
        r = await c.get("/api/services/status", headers={"X-API-Key": READ_KEY})
    assert r.status_code == 200
    assert r.json() == {"enabled": False, "services": []}


async def test_history_requires_a_read_key(svc_client):
    r = await svc_client.get("/api/services/nginx/history")
    assert r.status_code == 401


async def test_history_filters_the_range(db, svc_client):
    await pr.insert_results(db, [
        {"ts": 100, "service_id": "nginx", "status": "online", "latency_ms": 1, "http_status": 200},
        {"ts": 200, "service_id": "nginx", "status": "online", "latency_ms": 1, "http_status": 200},
        {"ts": 300, "service_id": "nginx", "status": "online", "latency_ms": 1, "http_status": 200},
    ])
    r = await svc_client.get("/api/services/nginx/history?from=150&to=250",
                             headers={"X-API-Key": READ_KEY})
    assert r.status_code == 200
    assert [row["ts"] for row in r.json()["rows"]] == [200]


async def test_history_unknown_service_is_404(svc_client):
    r = await svc_client.get("/api/services/not-a-service/history?from=0&to=10",
                             headers={"X-API-Key": READ_KEY})
    assert r.status_code == 404


async def test_history_from_after_to_is_422(svc_client):
    r = await svc_client.get("/api/services/nginx/history?from=50&to=10",
                             headers={"X-API-Key": READ_KEY})
    assert r.status_code == 422


async def test_history_accepts_admin_key_as_read_tier(svc_client):
    r = await svc_client.get("/api/services/nginx/history?from=0&to=10",
                             headers={"X-API-Key": ADMIN_KEY})
    assert r.status_code == 200
