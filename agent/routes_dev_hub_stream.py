"""Routes for central log streaming (feature-552). The route names are kept so the console's
status panel still loads. The ingest URL and token are not settable here: they come from the
environment, and a request that tries to set them is refused (422)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from . import dev_hub_settings, dev_hub_stream
from .auth import require_admin, require_read

router = APIRouter(tags=["dev-hub-stream"])
_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


@router.get("/dev-hub-stream/status")
async def get_status(_key: str = Depends(require_read)):
    return await dev_hub_stream.status()


class StreamingSettingsUpdate(BaseModel):
    # extra="forbid": a token or URL field is a 422, not silently ignored.
    model_config = {"extra": "forbid"}

    enabled: bool | None = None
    level: str | None = None


@router.put("/dev-hub-stream/settings")
async def update_settings(body: StreamingSettingsUpdate, _key: str = Depends(require_admin)):
    patch: dict = {}
    if body.enabled is not None:
        patch["enabled"] = body.enabled
    if body.level is not None and body.level.strip():
        level = body.level.strip().upper()
        if level not in _LEVELS:
            raise HTTPException(status_code=422, detail=f"level must be one of {sorted(_LEVELS)}")
        patch["level"] = level

    if not patch:
        return await dev_hub_stream.status()

    try:
        await dev_hub_settings.update(patch)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    await dev_hub_stream.apply_live_settings()
    return await dev_hub_stream.status()
