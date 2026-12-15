"""Auth for pi-hub-agent: environment keys (break-glass) and managed client keys (feature-510).

Tiers:
  * ``require_read``  — any valid key (environment read or admin, or a managed key of either tier).
  * ``require_admin`` — admin tier only (environment admin key, or a managed admin key).

Environment keys are checked first, are never rate limited, and never reach the audit table
as a value. Managed keys are looked up by SHA-256 hash on every request (so revocation is
immediate), and are limited per key by a token bucket (``rate_limit.RATE_LIMITER``).

WebSocket auth has two paths:
  * ``X-API-Key`` on the upgrade request. Only the console's nginx sets it (bug-928, Mode A).
    The key is checked at connect, with no first frame.
  * A first frame ``{"type":"auth","key":"…"}`` within ``cfg.ws_auth_timeout_s`` seconds,
    for direct callers. A ``?key=`` query param would leak into nginx access logs.
On failure the server closes with 4401 (invalid or missing key) or 4429 (rate limited).
"""
from __future__ import annotations

import asyncio
import math
import secrets
import time
from datetime import datetime, timezone
from typing import Any

from fastapi import Depends, HTTPException, Request, WebSocket
from fastapi.security import APIKeyHeader

from . import audit, client_keys
from .config import cfg
from .rate_limit import RATE_LIMITER

_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

WS_CLOSE_AUTH = 4401
WS_CLOSE_RATE = 4429


def _matches(candidate: str, expected: str) -> bool:
    """Constant-time equality that never returns True for an unset expected key."""
    if not candidate or not expected:
        return False
    return secrets.compare_digest(candidate, expected)


def verify_key(api_key: str | None, *, admin: bool) -> str:
    """Environment-key check only. Returns the tier name or raises HTTPException.

    ``admin=False`` accepts read or admin; ``admin=True`` accepts admin only.
    """
    if not api_key:
        raise HTTPException(status_code=401, detail="X-API-Key header required")
    if _matches(api_key, cfg.admin_key):
        return "admin"
    if not admin and _matches(api_key, cfg.read_key):
        return "read"
    if _matches(api_key, cfg.read_key):
        # valid read key presented to an admin-only route
        raise HTTPException(status_code=403, detail="Admin API key required")
    raise HTTPException(status_code=401, detail="Invalid API key")


def _tier_for(key: str, *, admin: bool) -> str | None:
    """Environment-key tier for a presented key, or None. ``admin=True`` accepts admin only."""
    if _matches(key, cfg.admin_key):
        return "admin"
    if not admin and _matches(key, cfg.read_key):
        return "read"
    return None


def _state_db(obj: Any) -> Any:
    app = getattr(obj, "app", None)
    return getattr(getattr(app, "state", None), "db", None)


async def _deny(db: Any, key_id: str, reason: str) -> None:
    if db is None:
        return
    await audit.record(db, actor=f"key:{key_id}", ip="", action="auth.denied",
                       target=key_id, result="denied", detail=reason)


async def authenticate(api_key: str | None, *, admin: bool, db: Any, ip: str = "") -> tuple[str, str]:
    """Returns (tier, actor). actor is ``env:<tier>`` or ``key:<id>``. Raises HTTPException.

    Rate-limited requests raise 429 with ``Retry-After``.
    """
    if not api_key:
        raise HTTPException(status_code=401, detail="X-API-Key header required")
    if _matches(api_key, cfg.admin_key):
        return "admin", "env:admin"
    if _matches(api_key, cfg.read_key):
        if admin:
            raise HTTPException(status_code=403, detail="Admin API key required")
        return "read", "env:read"
    if db is None:
        raise HTTPException(status_code=401, detail="Invalid API key")

    row = await client_keys.find_by_hash(db, client_keys.hash_key(api_key))
    if row is None:
        raise HTTPException(status_code=401, detail="Invalid API key")
    key_id = row["id"]
    now = client_keys.now_utc()
    if row["status"] == "revoked":
        await _deny(db, key_id, "revoked")
        raise HTTPException(status_code=401, detail="Invalid API key")
    if row["status"] == "rotating":
        revoke_at = client_keys.parse_ts(row["revoke_at"])
        if revoke_at is None or revoke_at <= now:
            await _deny(db, key_id, "rotated-out")
            raise HTTPException(status_code=401, detail="Invalid API key")
    if admin and row["tier"] == "read":
        await _deny(db, key_id, "tier")
        raise HTTPException(status_code=403, detail="Admin API key required")

    allowed, retry = RATE_LIMITER.check(key_id, int(row["rate_per_min"]), time.monotonic())
    if not allowed:
        await _deny(db, key_id, "rate-limited")
        raise HTTPException(status_code=429, detail="Rate limit exceeded",
                            headers={"Retry-After": str(max(1, math.ceil(retry)))})
    await client_keys.touch_last_used(db, key_id, now)
    return row["tier"], f"key:{key_id}"


async def require_read(request: Request, api_key: str | None = Depends(_api_key_header)) -> str:
    tier, actor = await authenticate(api_key, admin=False, db=_state_db(request),
                                     ip=request.client.host if request.client else "")
    request.state.actor = actor
    return tier


async def require_admin(request: Request, api_key: str | None = Depends(_api_key_header)) -> str:
    tier, actor = await authenticate(api_key, admin=True, db=_state_db(request),
                                     ip=request.client.host if request.client else "")
    request.state.actor = actor
    return tier


async def ws_authenticate(ws: WebSocket, *, admin: bool = False) -> str:
    """Accept the socket and authenticate it. Returns the tier name.

    A valid ``X-API-Key`` header is checked first and needs no further frame. Otherwise
    the first frame must carry the key. Closes the socket (4401, or 4429 when rate
    limited) and raises ``ConnectionError`` on any failure so the caller can ``return``.
    """
    db = _state_db(ws)
    header_key = ws.headers.get("x-api-key")
    if header_key:
        await ws.accept()
        try:
            tier, _ = await authenticate(header_key, admin=admin, db=db)
        except HTTPException as exc:
            code = WS_CLOSE_RATE if exc.status_code == 429 else WS_CLOSE_AUTH
            await ws.close(code=code, reason=str(exc.detail)[:100])
            raise ConnectionError("ws auth: header key refused") from exc
        return tier

    await ws.accept()
    try:
        raw = await asyncio.wait_for(ws.receive_json(), timeout=cfg.ws_auth_timeout_s)
    except (asyncio.TimeoutError, Exception):  # noqa: BLE001 — malformed frame closes too
        await ws.close(code=WS_CLOSE_AUTH, reason="auth frame required")
        raise ConnectionError("ws auth: no valid first frame")

    if not isinstance(raw, dict) or raw.get("type") != "auth" or not raw.get("key"):
        await ws.close(code=WS_CLOSE_AUTH, reason="expected {type:auth,key:…}")
        raise ConnectionError("ws auth: bad frame shape")

    try:
        tier, _ = await authenticate(str(raw["key"]), admin=admin, db=db)
    except HTTPException as exc:
        code = WS_CLOSE_RATE if exc.status_code == 429 else WS_CLOSE_AUTH
        await ws.close(code=code, reason="invalid key")
        raise ConnectionError("ws auth: invalid key") from exc
    return tier
