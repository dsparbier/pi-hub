"""Admin routes for managed client keys (feature-510). Admin tier only.

  POST   /api/keys                 create; the value is returned once
  GET    /api/keys                 list (never a value or hash)
  POST   /api/keys/{id}/revoke     revoke (idempotent)
  DELETE /api/keys/{id}            delete; only a revoked key (409 otherwise)
  POST   /api/keys/{id}/rotate     new key; the old one stays valid for the overlap
Every action writes an audit row carrying the key id, never the value.
"""
from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field

from . import audit, client_keys
from .auth import require_admin
from .config import DEFAULT_RATE_PER_MIN, MAX_OVERLAP_MINUTES, MAX_RATE_PER_MIN

router = APIRouter(prefix="/api/keys", tags=["client-keys"], dependencies=[Depends(require_admin)])


class KeyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    tier: Literal["read", "admin"]
    rate_per_min: int = Field(default=DEFAULT_RATE_PER_MIN, ge=1, le=MAX_RATE_PER_MIN)


class RotateBody(BaseModel):
    overlap_minutes: int = Field(default=60, ge=0, le=MAX_OVERLAP_MINUTES)


def _db(request: Request):
    return request.app.state.db


def _ip(request: Request) -> str:
    return request.client.host if request.client else ""


async def _audit(request: Request, action: str, target: str, params: dict | None = None) -> None:
    await audit.record(_db(request), actor=getattr(request.state, "actor", "unknown"),
                       ip=_ip(request), action=action, target=target, params=params)


def _public(row: dict) -> dict:
    return {k: row[k] for k in ("id", "name", "tier", "last4", "rate_per_min", "status",
                                "created_at", "revoke_at", "revoked_at", "last_used_at")}


@router.post("", status_code=201)
async def create_key(body: KeyCreate, request: Request):
    new = await client_keys.create(_db(request), name=body.name, tier=body.tier,
                                   rate_per_min=body.rate_per_min)
    await _audit(request, "key.create", new["id"], {"tier": body.tier, "last4": new["last4"]})
    return new


@router.get("")
async def list_keys(request: Request):
    return {"keys": [_public(r) for r in await client_keys.list_keys(_db(request))]}


@router.post("/{key_id}/revoke")
async def revoke_key(key_id: str, request: Request):
    row = await client_keys.revoke(_db(request), key_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Unknown key")
    await _audit(request, "key.revoke", key_id, {"last4": row["last4"]})
    return _public(row)


@router.delete("/{key_id}", status_code=204)
async def delete_key(key_id: str, request: Request):
    outcome = await client_keys.delete(_db(request), key_id)
    if outcome == "not_found":
        raise HTTPException(status_code=404, detail="Unknown key")
    if outcome == "active":
        raise HTTPException(status_code=409, detail="Revoke the key before deleting it")
    await _audit(request, "key.delete", key_id)
    return Response(status_code=204)


@router.post("/{key_id}/rotate", status_code=201)
async def rotate_key(key_id: str, request: Request, body: RotateBody | None = None):
    overlap = body.overlap_minutes if body is not None else 60
    new = await client_keys.rotate(_db(request), key_id, overlap)
    if new is None:
        raise HTTPException(status_code=404, detail="Unknown key")
    await _audit(request, "key.rotate", key_id, {"new_id": new["id"], "overlap_minutes": overlap})
    return new
