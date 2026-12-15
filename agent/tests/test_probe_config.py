"""PROBE_* settings (feature-145, plan T1).

Defaults are read from the dataclass field defaults (evaluated at import). The env parsing
is tested through the ``_int`` / ``_bool`` helpers, so no test reloads ``agent.config``.
"""
from __future__ import annotations

from dataclasses import fields

import pytest

from agent import config as config_mod
from agent.config import Config


def _default(name: str):
    return next(f for f in fields(Config) if f.name == name).default


def test_defaults():
    assert _default("probe_enabled") is True
    assert _default("probe_interval_s") == 60
    assert _default("probe_timeout_s") == 6
    assert _default("probe_concurrency") == 4
    assert _default("probe_retention_days") == 14


@pytest.mark.parametrize("raw,expected", [("false", False), ("0", False), ("true", True), ("on", True)])
def test_probe_enabled_env_parsing(monkeypatch, raw, expected):
    monkeypatch.setenv("PROBE_ENABLED", raw)
    assert config_mod._bool("PROBE_ENABLED", True) is expected


def test_probe_int_env_parsing(monkeypatch):
    monkeypatch.setenv("PROBE_INTERVAL_S", "5")
    monkeypatch.setenv("PROBE_CONCURRENCY", "7")
    assert config_mod._int("PROBE_INTERVAL_S", 60) == 5
    assert config_mod._int("PROBE_CONCURRENCY", 4) == 7


def test_invalid_int_falls_back_to_default(monkeypatch):
    monkeypatch.setenv("PROBE_INTERVAL_S", "soon")
    assert config_mod._int("PROBE_INTERVAL_S", 60) == 60


def test_unset_env_uses_default(monkeypatch):
    monkeypatch.delenv("PROBE_TIMEOUT_S", raising=False)
    assert config_mod._int("PROBE_TIMEOUT_S", 6) == 6
