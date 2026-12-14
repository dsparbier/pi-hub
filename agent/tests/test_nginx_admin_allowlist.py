"""The console's nginx sends the admin key only to the paths its allowlist names (bug-928).

The allowlist lives in nginx/templates/default.conf.template. This test keeps it in step
with the agent's routes: every REST route that depends on require_admin must match it, and
no read route may. The two admin WebSocket routes (exec, task socket) are listed by hand
because the WebSocket tier is set by ws_authenticate(admin=True), not a dependency.
"""
import re
from pathlib import Path

from fastapi.routing import APIRoute

from agent.app import app
from agent.auth import require_admin

TEMPLATE = Path(__file__).resolve().parents[2] / "nginx" / "templates" / "default.conf.template"
ADMIN_WS_PATHS = {"/api/containers/{cid}/exec", "/api/tasks/{task_id}"}


def _allowlist():
    for line in TEMPLATE.read_text().splitlines():
        if line.startswith("    location ~ ^/agent/("):
            body = line.split("location ~ ", 1)[1].rsplit(" {", 1)[0].strip()
            return re.compile(body)
    raise AssertionError("admin location not found in the nginx template")


def _depends_on_admin(dep) -> bool:
    if dep.call is require_admin:
        return True
    return any(_depends_on_admin(d) for d in dep.dependencies)


def _concrete(path: str) -> str:
    return re.sub(r"\{[^}]+\}", "abc", path)


def test_every_admin_rest_route_is_on_the_admin_allowlist():
    allow = _allowlist()
    admin_rest = [
        r.path for r in app.routes
        if isinstance(r, APIRoute) and _depends_on_admin(r.dependant)
    ]
    assert admin_rest, "expected admin REST routes"
    for path in admin_rest:
        assert allow.match("/agent" + _concrete(path)), path


def test_no_read_route_is_on_the_admin_allowlist():
    allow = _allowlist()
    admin_rest = {
        r.path for r in app.routes
        if isinstance(r, APIRoute) and _depends_on_admin(r.dependant)
    }
    for route in app.routes:
        path = getattr(route, "path", None)
        if path is None or path in admin_rest or path in ADMIN_WS_PATHS:
            continue
        assert not allow.match("/agent" + _concrete(path)), f"read route on admin allowlist: {path}"
