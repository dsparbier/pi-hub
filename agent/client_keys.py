"""Managed client API keys for pi-hub-agent (feature-510, FLEET-ACCESS-STANDARD 1, 2, 4).

A key value is shown once, at create or rotate. Only its SHA-256 hash and last four
characters are stored. Keys are revoked before they are deleted. Rotation leaves the old
key valid until its ``revoke_at`` time (the overlap window).
"""
from __future__ import annotations

import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from .db import Database

PREFIX = "pha_"
_LAST_USED_WRITE_S = 60.0
_last_used_written: dict[str, datetime] = {}


def generate_key() -> str:
    return PREFIX + secrets.token_urlsafe(32)


def hash_key(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def parse_ts(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


_PUBLIC_COLS = ("id, name, tier, last4, rate_per_min, status, created_at, "
                "revoke_at, revoked_at, last_used_at")


async def create(db: Database, *, name: str, tier: str, rate_per_min: int,
                 now: datetime | None = None) -> dict[str, Any]:
    now = now or now_utc()
    value = generate_key()
    row = {
        "id": "k_" + uuid.uuid4().hex[:12], "name": name, "tier": tier,
        "last4": value[-4:], "rate_per_min": rate_per_min, "status": "active",
        "created_at": now.isoformat(),
    }
    await db.execute(
        "INSERT INTO agent_client_keys (id, name, tier, key_hash, last4, rate_per_min, "
        "status, created_at) VALUES (?,?,?,?,?,?,?,?)",
        (row["id"], name, tier, hash_key(value), row["last4"], rate_per_min,
         "active", row["created_at"]),
    )
    return {**row, "value": value}


async def list_keys(db: Database) -> list[dict[str, Any]]:
    return await db.query(f"SELECT {_PUBLIC_COLS} FROM agent_client_keys ORDER BY created_at, id")


async def get(db: Database, key_id: str) -> dict[str, Any] | None:
    return await db.query_one(f"SELECT {_PUBLIC_COLS} FROM agent_client_keys WHERE id = ?", (key_id,))


async def find_by_hash(db: Database, key_hash: str) -> dict[str, Any] | None:
    return await db.query_one(
        "SELECT id, name, tier, status, rate_per_min, revoke_at FROM agent_client_keys "
        "WHERE key_hash = ?", (key_hash,))


async def revoke(db: Database, key_id: str, now: datetime | None = None) -> dict[str, Any] | None:
    row = await get(db, key_id)
    if row is None:
        return None
    if row["status"] != "revoked":
        now = now or now_utc()
        await db.execute(
            "UPDATE agent_client_keys SET status='revoked', revoked_at=? WHERE id=?",
            (now.isoformat(), key_id))
        row = await get(db, key_id)
    return row


async def delete(db: Database, key_id: str) -> str:
    """'deleted', 'not_found', or 'active' (refused: revoke first)."""
    row = await get(db, key_id)
    if row is None:
        return "not_found"
    if row["status"] != "revoked":
        return "active"
    await db.execute("DELETE FROM agent_client_keys WHERE id=?", (key_id,))
    return "deleted"


async def rotate(db: Database, key_id: str, overlap_minutes: int,
                 now: datetime | None = None) -> dict[str, Any] | None:
    """New key with the same name, tier and limit. The old key is valid for the overlap."""
    old = await get(db, key_id)
    if old is None:
        return None
    now = now or now_utc()
    new = await create(db, name=old["name"], tier=old["tier"],
                       rate_per_min=old["rate_per_min"], now=now)
    if overlap_minutes == 0:
        await db.execute(
            "UPDATE agent_client_keys SET status='revoked', revoked_at=? WHERE id=?",
            (now.isoformat(), key_id))
    else:
        await db.execute(
            "UPDATE agent_client_keys SET status='rotating', revoke_at=? WHERE id=?",
            ((now + timedelta(minutes=overlap_minutes)).isoformat(), key_id))
    return new


async def touch_last_used(db: Database, key_id: str, now: datetime | None = None) -> None:
    """Writes at most once a minute per key, so every request does not cost a database write."""
    now = now or now_utc()
    last = _last_used_written.get(key_id)
    if last is not None and (now - last).total_seconds() < _LAST_USED_WRITE_S:
        return
    _last_used_written[key_id] = now
    await db.execute("UPDATE agent_client_keys SET last_used_at=? WHERE id=?",
                     (now.isoformat(), key_id))
