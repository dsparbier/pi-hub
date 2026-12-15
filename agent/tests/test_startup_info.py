"""feature-455: the fleet start-up block (FLEET-STARTUP-INFO-STANDARD v1.0).

Offline: reads the repo's compose, overlay, version and script files. Does not mock the compose file.
"""
import re
from pathlib import Path

from agent import __version__
from agent.startup import STARTUP_FIELDS, startup_block, startup_info

ROOT = Path(__file__).resolve().parents[2]


def _env(text: str, service: str) -> dict[str, str]:
    """KEY=VALUE pairs under one service's environment list in a compose file."""
    m = re.search(rf"^  {re.escape(service)}:\n(.*?)(?=^  \S|\Z)", text, re.M | re.S)
    assert m, f"service {service} not found"
    pairs = re.findall(r"^      - ([A-Z_]+)=(\S+)$", m.group(1), re.M)
    return dict(pairs)


def _ui_version() -> str:
    return re.search(r"version = '([^']+)'", (ROOT / "src/version.js").read_text()).group(1)


def test_six_fixed_labels_in_order():
    assert [label for _, label in STARTUP_FIELDS] == [
        "Frontend Host", "Frontend Port", "Frontend UI Ver",
        "Backend Host", "Backend Port", "Backend API Ver",
    ]


def test_missing_and_blank_values_read_dash():
    info = startup_info({"FRONTEND_HOST": "  ", "BACKEND_PORT": "31106"})
    assert info["FRONTEND_HOST"] == "-"
    assert info["BACKEND_PORT"] == "31106"
    assert info["FRONTEND_UI_VER"] == "-"


def test_block_has_heading_and_one_line_per_field():
    block = startup_block({k: f"v-{k}" for k, _ in STARTUP_FIELDS}).splitlines()
    assert block[0] == "Pi-Hub start-up"
    assert block[1] == "  Frontend Host: v-FRONTEND_HOST"
    assert len(block) == 1 + len(STARTUP_FIELDS)


def test_compose_frontend_versions_equal_release_files():
    env = _env((ROOT / "docker-compose.yml").read_text(), "pi-hub")
    assert env["FRONTEND_UI_VER"] == _ui_version()


def test_compose_backend_version_equals_agent_version():
    env = _env((ROOT / "docker-compose.yml").read_text(), "pi-hub-agent")
    assert env["BACKEND_API_VER"] == __version__


def test_every_printing_service_sets_all_six_keys():
    text = (ROOT / "docker-compose.yml").read_text()
    for service in ("pi-hub", "pi-hub-agent"):
        env = _env(text, service)
        assert all(k in env for k, _ in STARTUP_FIELDS), service


def test_pi_overlay_sets_both_host_values_only():
    text = (ROOT / "docker-compose.pi.yml").read_text()
    for service in ("pi-hub", "pi-hub-agent"):
        env = _env(text, service)
        assert env["FRONTEND_HOST"] == "pi-hub.local"
        assert env["BACKEND_HOST"] == "pi-hub.local"
        assert "FRONTEND_PORT" not in env and "BACKEND_API_VER" not in env


def test_console_entrypoint_prints_all_six_labels_and_is_wired():
    script = (ROOT / "nginx/11-startup-info.sh").read_text()
    for _, label in STARTUP_FIELDS:
        assert f"{label}:" in script
    assert "11-startup-info.sh" in (ROOT / "Dockerfile").read_text()
