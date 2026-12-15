---
artefact: scope
item: enhancement-244
ref: "[244] Write missing User-Guide.md / Developer-Guide.md / Installation-Guide.md"
project: pi-hub
version: 1
status: draft
supersedes: null
based_on: []
created: 2026-12-15T12:30:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [244] Write missing User-Guide.md / Developer-Guide.md / Installation-Guide.md

## Decision
Write the three guides the other fleet hubs have, in `docs/`, as they are described in the repo today. Each guide is checked against the code and config it describes, not copied from the Notion page.

- `docs/Installation-Guide.md`: prerequisites; `docker compose up -d --build` on the dev box; the Pi overlay (`docker-compose.pi.yml`); host ports (console 31106); the agent's settings from `.env.example` (`SQL_HUB_URL`, `SQL_HUB_DB_NAME`, `PROBE_*`); how to check the start-up block.
- `docs/User-Guide.md`: the console: the sidebar groups, the service list and health checks, the service console tabs, Settings (the refresh and timeout settings applied by [159]), the log viewer, the container and host views of the agent, and the probe results on the IP Ping card.
- `docs/Developer-Guide.md`: repo layout (`src/`, `agent/`, `tests/`, `docs/`); `npm test`, `npm run lint`, `npm run build`; `pytest` in `agent/` through `scripts/pytest-gate.sh`; CI; the version rule (`package.json`, `src/version.js`, `agent/__init__.py`); the probe list and its drift test; how to add a service (`src/config/services.js` and `agent/probe_targets.json`).

## In scope
- The three files above. No change to code.
- Each guide cites the file or command it describes.

## Out of scope
- `docs/kh-publish.json` and the Knowledge-Hub publish (Close step, separate).
- Rewriting AGENT.md or the Notion page.

## Acceptance criteria
1. The three guides exist in `docs/`, named as the other hubs name them.
2. Every command in them runs as written, or is marked as needing the Pi.
3. Every port and env name matches `docker-compose.yml`, `docker-compose.pi.yml` and `.env.example`.

## Path and estimate
- Docs only, one project, no schema, API or dependency change, no open question. Fast path. Estimate 3.

## Open questions
None.
