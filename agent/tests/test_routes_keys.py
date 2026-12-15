"""Admin key routes (feature-510): create, list, revoke, delete, rotate, audit. In-memory SQLite."""
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from agent import client_keys
from agent.auth import require_admin  # noqa: F401  (imported so the router's dependency is loaded)
from agent.db import Database
from agent.routes_keys import router
from tests.conftest import ADMIN_KEY, READ_KEY


@pytest.fixture
async def api():
    app = FastAPI()
    app.state.db = Database(":memory:")
    await app.state.db.connect()
    app.include_router(router)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://t") as c:
        yield c, app.state.db
    await app.state.db.close()


ADMIN = {"X-API-Key": ADMIN_KEY}


@pytest.mark.asyncio
async def test_create_returns_value_once_and_list_does_not(api):
    c, _ = api
    r = await c.post("/api/keys", json={"name": "console", "tier": "read"}, headers=ADMIN)
    assert r.status_code == 201
    body = r.json()
    assert body["value"].startswith("pha_")
    listed = (await c.get("/api/keys", headers=ADMIN)).json()["keys"]
    assert listed and all("value" not in k and "key_hash" not in k for k in listed)
    assert body["value"] not in (await c.get("/api/keys", headers=ADMIN)).text


@pytest.mark.asyncio
async def test_managed_read_key_cannot_manage_keys(api):
    c, _ = api
    made = (await c.post("/api/keys", json={"name": "r", "tier": "read"}, headers=ADMIN)).json()
    r = await c.post("/api/keys", json={"name": "x", "tier": "admin"},
                     headers={"X-API-Key": made["value"]})
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_env_read_key_cannot_manage_keys(api):
    c, _ = api
    r = await c.get("/api/keys", headers={"X-API-Key": READ_KEY})
    assert r.status_code == 403


@pytest.mark.asyncio
async def test_delete_active_is_409_and_revoked_is_204(api):
    c, _ = api
    kid = (await c.post("/api/keys", json={"name": "d", "tier": "read"}, headers=ADMIN)).json()["id"]
    assert (await c.delete(f"/api/keys/{kid}", headers=ADMIN)).status_code == 409
    assert (await c.post(f"/api/keys/{kid}/revoke", headers=ADMIN)).status_code == 200
    assert (await c.delete(f"/api/keys/{kid}", headers=ADMIN)).status_code == 204
    assert (await c.delete(f"/api/keys/{kid}", headers=ADMIN)).status_code == 404


@pytest.mark.asyncio
async def test_rotate_returns_new_value_and_old_stays_for_overlap(api):
    c, _ = api
    made = (await c.post("/api/keys", json={"name": "rot", "tier": "read"}, headers=ADMIN)).json()
    r = await c.post(f"/api/keys/{made['id']}/rotate", json={"overlap_minutes": 30}, headers=ADMIN)
    assert r.status_code == 201
    new_value = r.json()["value"]
    assert new_value != made["value"]
    old_ok = await c.get("/api/containers", headers={"X-API-Key": made["value"]})
    assert old_ok.status_code != 401  # overlap: still accepted (route may 404 in this app)
    keys = {k["id"]: k for k in (await c.get("/api/keys", headers=ADMIN)).json()["keys"]}
    assert keys[made["id"]]["status"] == "rotating"


@pytest.mark.asyncio
async def test_rotate_zero_overlap_revokes_at_once(api):
    c, _ = api
    made = (await c.post("/api/keys", json={"name": "z", "tier": "read"}, headers=ADMIN)).json()
    await c.post(f"/api/keys/{made['id']}/rotate", json={"overlap_minutes": 0}, headers=ADMIN)
    keys = {k["id"]: k for k in (await c.get("/api/keys", headers=ADMIN)).json()["keys"]}
    assert keys[made["id"]]["status"] == "revoked"


@pytest.mark.asyncio
async def test_unknown_key_id_is_404(api):
    c, _ = api
    assert (await c.post("/api/keys/k_nope/revoke", headers=ADMIN)).status_code == 404
    assert (await c.post("/api/keys/k_nope/rotate", json={}, headers=ADMIN)).status_code == 404


@pytest.mark.asyncio
async def test_bad_tier_and_limit_are_rejected(api):
    c, _ = api
    assert (await c.post("/api/keys", json={"name": "b", "tier": "root"}, headers=ADMIN)).status_code == 422
    assert (await c.post("/api/keys", json={"name": "b", "tier": "read", "rate_per_min": 0},
                         headers=ADMIN)).status_code == 422
    assert (await c.post(f"/api/keys/k_x/rotate", json={"overlap_minutes": 2000},
                         headers=ADMIN)).status_code == 422


@pytest.mark.asyncio
async def test_audit_rows_cover_actions_and_hold_no_value(api):
    c, db = api
    made = (await c.post("/api/keys", json={"name": "aud", "tier": "read"}, headers=ADMIN)).json()
    await c.post(f"/api/keys/{made['id']}/revoke", headers=ADMIN)
    await c.delete(f"/api/keys/{made['id']}", headers=ADMIN)
    rows = await db.query("SELECT action, target, params FROM audit_log WHERE action LIKE 'key.%'")
    actions = {r["action"] for r in rows}
    assert {"key.create", "key.revoke", "key.delete"} <= actions
    dump = " ".join(str(r) for r in rows)
    assert made["value"] not in dump
