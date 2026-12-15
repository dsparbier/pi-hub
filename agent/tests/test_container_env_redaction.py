"""The container inspect route blanks secret-named environment values (feature-552)."""
from __future__ import annotations

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from agent.deps import get_docker
from agent.routes_containers_ro import redact_container_env, router
from tests.conftest import READ_KEY


class InspectDocker:
    def __init__(self, env):
        self._env = env

    async def inspect(self, cid):
        return {
            "Id": cid,
            "Name": "/pi-hub-agent",
            "Config": {"Labels": {}, "Env": self._env},
            "State": {"Status": "running"},
        }


ENV = [
    "PATH=/usr/bin",
    "PI_HUB_LOG_URL=ws://ingest.example:9000/ws/logs",
    "PI_HUB_LOG_TOKEN=super-secret-log-token",
    "AGENT_READ_KEY=read-secret",
    "SQL_HUB_API_KEY=sql-secret",
    "DB_PASSWORD=pw-secret",
]


def test_redact_blanks_secret_names_and_keeps_others():
    out = redact_container_env({"Config": {"Env": ENV}})
    env = out["Config"]["Env"]
    assert "PI_HUB_LOG_TOKEN=***redacted***" in env
    assert "AGENT_READ_KEY=***redacted***" in env
    assert "SQL_HUB_API_KEY=***redacted***" in env
    assert "DB_PASSWORD=***redacted***" in env
    assert "PATH=/usr/bin" in env
    assert "PI_HUB_LOG_URL=ws://ingest.example:9000/ws/logs" in env


def test_redact_leaves_input_unchanged_and_tolerates_missing_config():
    original = {"Config": {"Env": ["PI_HUB_LOG_TOKEN=x"]}}
    redact_container_env(original)
    assert original["Config"]["Env"] == ["PI_HUB_LOG_TOKEN=x"]  # a copy is returned
    assert redact_container_env({"Name": "/x"}) == {"Name": "/x"}
    assert redact_container_env({"Config": {"Env": None}}) == {"Config": {"Env": None}}


async def test_inspect_route_never_returns_the_log_token():
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_docker] = lambda: InspectDocker(ENV)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://t") as c:
        r = await c.get("/api/containers/abc123", headers={"X-API-Key": READ_KEY})
    assert r.status_code == 200
    body = r.text
    assert "super-secret-log-token" not in body
    assert "read-secret" not in body
    assert "PI_HUB_LOG_TOKEN=***redacted***" in body
