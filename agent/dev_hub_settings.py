"""Live, UI-configurable overrides for central log streaming: enable/disable and the
minimum level. Persisted in the metrics database's meta table (db.py's get_meta/set_meta),
so a change takes effect at once without a restart.

The Pi-Hub ingest URL and token are NOT here (feature-552). They come from the environment
(PI_HUB_LOG_URL, PI_HUB_LOG_TOKEN, see config.py). The token is never stored in the DB,
never accepted through the API, and never returned by it.

`set_db()` must be called once from app.py's lifespan, after the metrics DB connects.
"""
import json
import logging
import os
from typing import Any

logger = logging.getLogger(__name__)

_db: Any = None
_META_KEY = "dev_hub_stream_settings"
# Only these can be changed through the API. Anything else, including a token or URL, is refused.
_KEYS = {"enabled", "level"}


def set_db(db: Any) -> None:
    global _db
    _db = db


async def _read() -> dict:
    """Only the allowed keys. A value left by an older version (a DEV-Hub URL or API key) is
    dropped here and is not written back."""
    if _db is None:
        return {}
    try:
        raw = await _db.get_meta(_META_KEY)
        stored = json.loads(raw) if raw else {}
        return {k: v for k, v in stored.items() if k in _KEYS}
    except Exception:
        logger.warning("Failed to read %s from meta table, using defaults", _META_KEY, exc_info=True)
        return {}


async def get_all() -> dict[str, Any]:
    """Effective settings: persisted override > env-driven default."""
    overrides = await _read()
    return {
        "enabled": overrides.get(
            "enabled", os.environ.get("PI_HUB_LOG_STREAMING_ENABLED", "").lower() == "true"
        ),
        "level": overrides.get("level", "WARNING"),
    }


async def update(patch: dict[str, Any]) -> dict[str, Any]:
    """Merge `patch` (any subset of enabled/level, None values ignored) into the persisted
    overrides. Raises ValueError on an unknown key (including a token or URL), RuntimeError
    if set_db() was never called. Returns the new effective settings."""
    unknown = set(patch) - _KEYS
    if unknown:
        raise ValueError(f"unknown setting(s): {sorted(unknown)}")
    if _db is None:
        raise RuntimeError("dev_hub_settings.set_db() was never called — no database connection available")
    current = await _read()
    current.update({k: v for k, v in patch.items() if v is not None})
    await _db.set_meta(_META_KEY, json.dumps(current))
    return await get_all()
