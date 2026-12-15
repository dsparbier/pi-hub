"""``/api/services/*`` — background probe results (feature-145). All ``require_read``."""
from __future__ import annotations

import time

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from . import probes as pr
from .auth import require_read
from .config import cfg
from .db import Database, SqlHubDatabase
from .deps import get_db

router = APIRouter(prefix="/api", tags=["services"], dependencies=[Depends(require_read)])

DAY = 86400


def _known_ids() -> set[str]:
    return {t["id"] for t in pr.load_targets()}


@router.get("/services/status")
async def services_status(
    request: Request,
    db: Database | SqlHubDatabase = Depends(get_db),
):
    """Latest probe result per service. ``enabled`` is false when probing is switched off."""
    enabled = bool(cfg.probe_enabled and getattr(request.app.state, "probes", None) is not None)
    rows = await pr.latest_status(db) if enabled else []
    return {"enabled": enabled, "services": rows}


@router.get("/services/{service_id}/history")
async def services_history(
    service_id: str,
    ts_from: int | None = Query(None, alias="from", description="unix seconds, inclusive"),
    ts_to: int | None = Query(None, alias="to", description="unix seconds, inclusive"),
    db: Database | SqlHubDatabase = Depends(get_db),
):
    if service_id not in _known_ids():
        raise HTTPException(status_code=404, detail="unknown service")
    now = int(time.time())
    to_ = ts_to if ts_to is not None else now
    from_ = ts_from if ts_from is not None else to_ - DAY
    if from_ > to_:
        raise HTTPException(status_code=422, detail="'from' is after 'to'")
    rows = await pr.probe_history(db, service_id, from_, to_)
    return {"service_id": service_id, "from": from_, "to": to_, "rows": rows}
