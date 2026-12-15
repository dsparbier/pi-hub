---
artefact: scope
item: enhancement-455
ref: "[455] Start-up view: show frontend and backend host, port and version at start"
project: pi-hub
version: 1
status: draft
supersedes: null
based_on: []
created: 2026-12-15T12:20:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [455] Start-up view: show frontend and backend host, port and version at start

## Decision
Follow `_fleet/FLEET-STARTUP-INFO-STANDARD.md` v1.0 exactly: six fields, fixed labels, printed once at start.

| Field | Value | Source |
|---|---|---|
| Frontend Host | pi-hub.local | `docker-compose.pi.yml` overlay (host value only) |
| Frontend Port | 31106 | published port in `docker-compose.yml` (`0.0.0.0:31106:80`) |
| Frontend UI Ver | 1.9.6 | `src/version.js` |
| Backend Host | pi-hub.local | `docker-compose.pi.yml` overlay |
| Backend Port | 31106 | the agent has no published port; the console nginx is its only ingress, at `/agent/` (finding F-ACD-1). The agent is reached on the console port. |
| Backend API Ver | 0.6.1 | `agent/__init__.py` |

Decision on the open question in the item: the backend is `pi-hub-agent`, reached through the console at `/agent/`. The item's "port 31107" is not published (`docker port pi-hub-agent` shows none), so 31107 is not reported.

## In scope
- `docker-compose.yml`: the six `FRONTEND_*` / `BACKEND_*` environment entries on `pi-hub-agent` (backend) and a start-up echo for the static frontend. Dev values.
- `docker-compose.pi.yml`: `FRONTEND_HOST` and `BACKEND_HOST` set to `pi-hub.local`. Ports and versions unchanged.
- `agent/`: log the block once from the FastAPI lifespan (Python backend pattern, standard §3). Versions read from `agent/__init__.py`.
- Frontend: nginx serves the static bundle, so the block is printed from the container entrypoint, from the UI version in `src/version.js`. Build the value at image build time, not by copying it.
- Test: `agent/tests/test_startup_info.py` following tool-hub's `tests/test_startup_info.py` pattern. Checks: the six keys on each printing service; `FRONTEND_UI_VER` equals `src/version.js`; `BACKEND_API_VER` equals `agent/__init__.py`; the Pi overlay sets both host values; the formatter gives `-` for a missing value.

## Out of scope
- Changing any port or the agent's published ports.
- Other apps (their own scopes).

## Path and estimate
- Fast path: a few files in one project, no schema, public API or dependency change, no open question (the backend question is decided above).
- Estimate: 2.

## Open questions
None.
