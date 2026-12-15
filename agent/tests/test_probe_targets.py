"""agent/probe_targets.json stays in step with src/config/services.js (feature-145, Q2, plan T14)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from agent.probes import TARGETS_PATH, load_targets

ROOT = Path(__file__).resolve().parents[2]
SERVICES_JS = ROOT / "src" / "config" / "services.js"


def _services_js_targets() -> list[dict[str, str]]:
    """Top-level service entries only: ``  {`` opens one, ``    id:`` then ``    url:`` follow."""
    out: list[dict[str, str]] = []
    cur: dict[str, str] | None = None
    for line in SERVICES_JS.read_text(encoding="utf-8").splitlines():
        if re.match(r"^  \{\s*$", line):
            cur = {}
            continue
        m = re.match(r"^    id: '([^']+)'", line)
        if m and cur is not None:
            cur["id"] = m.group(1)
            continue
        m = re.match(r"^    url: '([^']+)'", line)
        if m and cur is not None and "id" in cur and "url" not in cur:
            cur["url"] = m.group(1)
            out.append(cur)
            cur = None
    return out


def test_probe_list_matches_services_js():
    expected = _services_js_targets()
    actual = load_targets()
    assert len(expected) == 18, "services.js parse changed: expected 18 top-level services"
    assert [(t["id"], t["url"]) for t in actual] == [(t["id"], t["url"]) for t in expected], (
        "agent/probe_targets.json has drifted from src/config/services.js; regenerate the list"
    )


def test_probe_list_file_is_valid_json_with_unique_ids():
    data = json.loads(TARGETS_PATH.read_text(encoding="utf-8"))
    ids = [t["id"] for t in data]
    assert len(ids) == len(set(ids))
    assert all(t["url"].startswith("http://") for t in data)
