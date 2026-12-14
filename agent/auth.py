"""Two-tier ``X-API-Key`` auth for pi-hub-agent.

Mirrors tool-hub ``src/auth/middleware.py`` in spirit (an ``APIKeyHeader`` +
``require_*`` dependencies) but with a fixed pair of env-provided keys and constant-time
comparison — there is no key store, no rate limiter, no dev bypass.

Tiers:
  * ``require_read``  — the read key *or* the admin key is accepted.
  * ``require_admin`` — only the admin key is accepted (used by Plan 2 writes).

WebSocket auth has two paths:
  * ``X-API-Key`` on the upgrade request. Only the console's nginx sets it (bug-928,
    Mode A): the browser cannot set WebSocket headers, and the agent publishes no port.
    The key is checked at connect, with no first frame.
  * A first frame ``{"type":"auth","key":"…"}`` within ``cfg.ws_auth_timeout_s`` seconds,
    for direct callers. A ``?key=`` query param would leak into nginx access logs, so it
    is not accepted.
On failure the server closes with code 4401.
"""
from __future__ import annotations

import asyncio
import secrets

from fastapi import Depends, HTTPException, WebSocket
from fastapi.security import APIKeyHeader

from .config import cfg

_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

WS_CLOSE_AUTH = 4401


def _matches(candidate: str, expected: str) -> bool:
    """Constant-time equality that never returns True for an unset expected key."""
    if not candidate or not expected:
        return False
    return secrets.compare_digest(candidate, expected)


def verify_key(api_key: str | None, *, admin: bool) -> str:
    """Return the tier name for a valid key, else raise HTTPException.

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


async def require_read(api_key: str | None = Depends(_api_key_header)) -> str:
    return verify_key(api_key, admin=False)


async def require_admin(api_key: str | None = Depends(_api_key_header)) -> str:
    return verify_key(api_key, admin=True)


def _tier_for(key: str, *, admin: bool) -> str | None:
    """Tier name for a presented key, or None. ``admin=True`` accepts the admin key only."""
    if _matches(key, cfg.admin_key):
        return "admin"
    if not admin and _matches(key, cfg.read_key):
        return "read"
    return None


async def ws_authenticate(ws: WebSocket, *, admin: bool = False) -> str:
    """Accept the socket and authenticate it. Returns the tier name.

    A valid ``X-API-Key`` header is checked first and needs no further frame. Otherwise
    the first frame must carry the key. Closes the socket (code 4401) and raises
    ``ConnectionError`` on any failure so the caller can simply ``return``.
    """
    header_key = ws.headers.get("x-api-key")
    if header_key:
        await ws.accept()
        tier = _tier_for(header_key, admin=admin)
        if tier is None:
            await ws.close(code=WS_CLOSE_AUTH, reason="invalid key")
            raise ConnectionError("ws auth: invalid key header")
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

    tier = _tier_for(str(raw["key"]), admin=admin)
    if tier is None:
        await ws.close(code=WS_CLOSE_AUTH, reason="invalid key")
        raise ConnectionError("ws auth: invalid key")
    return tier
