"""Tests for the project's stubs guard (copy of templates/stubs_guard.py). No live services."""

import pytest

from stubs import StubRefused, require_not_live, tag_stubbed


def test_dev_environment_runs_a_stub(monkeypatch):
    monkeypatch.setenv("APP_ENV", "dev")
    monkeypatch.delenv("APPROVED_STUBS", raising=False)
    require_not_live("STUB-1")  # no error


@pytest.mark.parametrize("env", ["live", "production", "PROD"])
def test_live_refuses_an_unapproved_stub(monkeypatch, env):
    monkeypatch.setenv("APP_ENV", env)
    monkeypatch.setenv("APPROVED_STUBS", "STUB-2")
    with pytest.raises(StubRefused, match="STUB-1"):
        require_not_live("STUB-1")


def test_live_runs_a_stub_the_deploy_approval_names(monkeypatch):
    monkeypatch.setenv("APP_ENV", "live")
    monkeypatch.setenv("APPROVED_STUBS", " STUB-1 , STUB-2 ")
    require_not_live("STUB-1")  # no error


def test_tag_stubbed_marks_the_result():
    assert tag_stubbed({"total": 0}, "STUB-1") == {"total": 0, "stubbed": True, "stub_id": "STUB-1"}
