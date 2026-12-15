"""Managed client keys (feature-510): store, authentication, rate limit. In-memory SQLite."""
from datetime import timedelta

import pytest
from fastapi import HTTPException

from agent import client_keys
from agent.auth import authenticate
from agent.db import Database
from agent.rate_limit import RateLimiter
from tests.conftest import ADMIN_KEY, READ_KEY


@pytest.fixture
async def db():
    d = Database(":memory:")
    await d.connect()
    yield d
    await d.close()


@pytest.mark.asyncio
async def test_create_stores_hash_only_and_value_is_not_listed(db):
    new = await client_keys.create(db, name="console", tier="read", rate_per_min=60)
    value = new["value"]
    assert value.startswith("pha_") and new["last4"] == value[-4:]
    row = await db.query_one("SELECT * FROM agent_client_keys WHERE id=?", (new["id"],))
    assert row["key_hash"] == client_keys.hash_key(value)
    assert value not in str(row)
    listed = await client_keys.list_keys(db)
    assert listed and all("value" not in r and "key_hash" not in r for r in listed)


@pytest.mark.asyncio
async def test_revoke_is_idempotent_and_delete_needs_revoke(db):
    new = await client_keys.create(db, name="k", tier="admin", rate_per_min=60)
    assert await client_keys.delete(db, new["id"]) == "active"
    assert (await client_keys.revoke(db, new["id"]))["status"] == "revoked"
    assert (await client_keys.revoke(db, new["id"]))["status"] == "revoked"
    assert await client_keys.delete(db, new["id"]) == "deleted"
    assert await client_keys.delete(db, new["id"]) == "not_found"


@pytest.mark.asyncio
async def test_rotate_keeps_old_key_for_overlap_then_refuses(db):
    old = await client_keys.create(db, name="svc", tier="read", rate_per_min=90)
    new = await client_keys.rotate(db, old["id"], overlap_minutes=30)
    assert new["tier"] == "read" and new["rate_per_min"] == 90 and new["id"] != old["id"]
    assert (await authenticate(old["value"], admin=False, db=db))[0] == "read"
    assert (await authenticate(new["value"], admin=False, db=db))[0] == "read"
    # the overlap ends: the old key is refused
    past = (client_keys.now_utc() - timedelta(minutes=1)).isoformat()
    await db.execute("UPDATE agent_client_keys SET revoke_at=? WHERE id=?", (past, old["id"]))
    with pytest.raises(HTTPException) as ei:
        await authenticate(old["value"], admin=False, db=db)
    assert ei.value.status_code == 401


@pytest.mark.asyncio
async def test_managed_read_key_is_refused_on_admin(db):
    new = await client_keys.create(db, name="ro", tier="read", rate_per_min=60)
    assert (await authenticate(new["value"], admin=False, db=db))[0] == "read"
    with pytest.raises(HTTPException) as ei:
        await authenticate(new["value"], admin=True, db=db)
    assert ei.value.status_code == 403


@pytest.mark.asyncio
async def test_managed_admin_key_passes_admin(db):
    new = await client_keys.create(db, name="op", tier="admin", rate_per_min=60)
    tier, actor = await authenticate(new["value"], admin=True, db=db)
    assert tier == "admin" and actor == f"key:{new['id']}"


@pytest.mark.asyncio
async def test_revoked_key_is_401_everywhere(db):
    new = await client_keys.create(db, name="gone", tier="admin", rate_per_min=60)
    await client_keys.revoke(db, new["id"])
    for admin in (False, True):
        with pytest.raises(HTTPException) as ei:
            await authenticate(new["value"], admin=admin, db=db)
        assert ei.value.status_code == 401


@pytest.mark.asyncio
async def test_unknown_and_missing_keys_are_401(db):
    for bad in (None, "", "pha_nope"):
        with pytest.raises(HTTPException) as ei:
            await authenticate(bad, admin=False, db=db)
        assert ei.value.status_code == 401


@pytest.mark.asyncio
async def test_environment_keys_still_work_and_are_not_limited(db):
    for _ in range(300):
        assert (await authenticate(READ_KEY, admin=False, db=db))[0] == "read"
    assert (await authenticate(ADMIN_KEY, admin=True, db=db))[0] == "admin"


@pytest.mark.asyncio
async def test_managed_key_rate_limit_returns_429_with_retry_after(db):
    new = await client_keys.create(db, name="slow", tier="read", rate_per_min=1)
    await authenticate(new["value"], admin=False, db=db)  # the one token
    with pytest.raises(HTTPException) as ei:
        await authenticate(new["value"], admin=False, db=db)
    assert ei.value.status_code == 429
    assert int(ei.value.headers["Retry-After"]) >= 1


def test_rate_limiter_burst_refill_and_isolation():
    rl = RateLimiter()
    assert rl.check("a", 2, now=0.0) == (True, 0.0)
    assert rl.check("a", 2, now=0.0)[0] is True
    allowed, retry = rl.check("a", 2, now=0.0)
    assert allowed is False and retry == pytest.approx(30.0)
    assert rl.check("a", 2, now=30.0)[0] is True   # one token refilled after 30 s
    assert rl.check("b", 2, now=0.0)[0] is True    # another key is unaffected


def test_rate_limiter_changed_rate_starts_fresh_bucket():
    rl = RateLimiter()
    rl.check("a", 1, now=0.0)
    assert rl.check("a", 1, now=0.0)[0] is False
    assert rl.check("a", 5, now=0.0)[0] is True
