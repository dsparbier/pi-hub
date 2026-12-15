"""Stub guard for the dev-cycle stubbing rules.

Copy this file into the project's package as `stubs.py` (once per project). Every stubbed operation calls
require_not_live(stub_id) first. The guard is configuration-driven: no stub ID is written in the code.

Configuration (environment variables):
  APP_ENV           the environment name. Live when it is one of LIVE_ENVIRONMENTS. Default "dev".
  APPROVED_STUBS    comma-separated stub IDs the deploy approval names for this release, e.g. "STUB-1,STUB-2".
"""

from __future__ import annotations

import os

LIVE_ENVIRONMENTS = frozenset({"live", "production", "prod"})


class StubRefused(RuntimeError):
    """A stub was called in a live environment without a deploy approval naming it."""


def current_environment() -> str:
    return os.environ.get("APP_ENV", "dev").strip().lower()


def approved_stubs() -> frozenset[str]:
    raw = os.environ.get("APPROVED_STUBS", "")
    return frozenset(part.strip() for part in raw.split(",") if part.strip())


def require_not_live(stub_id: str) -> None:
    """Refuse a stubbed operation in a live environment unless the deploy approval names this stub."""
    if current_environment() in LIVE_ENVIRONMENTS and stub_id not in approved_stubs():
        raise StubRefused(f"{stub_id} is a stub and the deploy approval does not name it for this live release")


def tag_stubbed(result: dict, stub_id: str) -> dict:
    """Mark a stub's result so a stubbed value cannot pass for a real one."""
    return {**result, "stubbed": True, "stub_id": stub_id}
