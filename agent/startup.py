"""Fleet start-up information block (feature-455, _fleet/FLEET-STARTUP-INFO-STANDARD.md v1.0).

Six fields, fixed labels, printed once at start. A value that is not set reads '-'.
"""
from __future__ import annotations

from typing import Mapping

APP_NAME = "Pi-Hub"

# Env var name, then the fixed label the standard requires.
STARTUP_FIELDS: tuple[tuple[str, str], ...] = (
    ("FRONTEND_HOST", "Frontend Host"),
    ("FRONTEND_PORT", "Frontend Port"),
    ("FRONTEND_UI_VER", "Frontend UI Ver"),
    ("BACKEND_HOST", "Backend Host"),
    ("BACKEND_PORT", "Backend Port"),
    ("BACKEND_API_VER", "Backend API Ver"),
)


def startup_info(env: Mapping[str, str]) -> dict[str, str]:
    """The six values from ``env``; an empty or missing value reads '-'."""
    return {name: (env.get(name) or "").strip() or "-" for name, _ in STARTUP_FIELDS}


def startup_block(env: Mapping[str, str]) -> str:
    """The block as printed: heading, then one labelled line per field."""
    info = startup_info(env)
    lines = [f"{APP_NAME} start-up"]
    lines += [f"  {label}: {info[name]}" for name, label in STARTUP_FIELDS]
    return "\n".join(lines)
