"""pi-hub-agent refuses to start unless both env keys are set and differ (bug-928 AC6)."""
import dataclasses

import pytest
from starlette.testclient import TestClient

import agent.app as app_mod


def test_refuses_equal_keys(monkeypatch):
    monkeypatch.setattr(app_mod, "cfg", dataclasses.replace(app_mod.cfg, read_key="same", admin_key="same"))
    with pytest.raises(RuntimeError, match="must differ"):
        with TestClient(app_mod.app):
            pass


def test_refuses_missing_key(monkeypatch):
    monkeypatch.setattr(app_mod, "cfg", dataclasses.replace(app_mod.cfg, read_key="", admin_key="x"))
    with pytest.raises(RuntimeError, match="must both be set"):
        with TestClient(app_mod.app):
            pass
