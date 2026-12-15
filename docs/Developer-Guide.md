# Pi-Hub — Developer Guide

Pi-Hub has two parts in one repository: the React console (`src/`) and the FastAPI backend `pi-hub-agent` (`agent/`). The console is a static build served by Nginx. The agent is a separate container.

Sources: `package.json`, `.github/workflows/ci.yml`, `agent/pytest.ini`, `agent/requirements-dev.txt`, `scripts/check-no-key.mjs`.

## Repository layout

| Path | Contents |
|---|---|
| `src/` | The console: `App.jsx`, `components/`, `config/` (`services.js`, `groups.js`), `hooks/`, `fleet/` (the health probes), `context/LoggerContext.jsx`, `styles/` |
| `agent/` | The backend: `app.py` (lifespan and routers), `routes_*.py`, `probes.py`, `probe_targets.json`, `startup.py`, `config.py`, `tests/` |
| `tests/` | The console's Node tests (`*.test.mjs`) |
| `nginx/` | The console's Nginx templates and the container start scripts (`10-require-keys.sh`, `11-startup-info.sh`) |
| `docs/` | Project docs: `AGENT.md`, `UI_MANIFEST.md`, `Project-Tracker.md` and these guides |
| `Dockerfile`, `docker-compose.yml`, `docker-compose.pi.yml` | Build and run. See the Installation Guide. |

## Commands

Console (run from the repo root, with Node 20):

```bash
npm ci               # install exactly the locked versions
npm run dev          # Vite dev server on port 3030
npm run build        # production build to dist/
npm test             # node --test tests/*.test.mjs (no live services)
npm run lint         # ESLint 9, flat config in eslint.config.js
npm run check:keys   # scripts/check-no-key.mjs: no API key in dist/ or src/
npm run preview      # serve the production build
```

Agent (from `agent/`, in a virtualenv):

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q          # uses agent/pytest.ini; integration tests are skipped by default
```

The release gate for the agent is the fleet script, which records a report in `agent/test-reports/`:

```bash
~/.claude/scripts/pytest-gate.sh agent <version>
```

Integration tests (marked `integration`) touch a real Docker socket or the host. They are skipped in CI and must stay that way.

## Continuous integration

`.github/workflows/ci.yml` runs on push and pull request to `main`, with read-only permissions and no secrets: `npm ci`, `npm run lint`, `npm test`, `npm run build`. Run the same four before a release.

## Versions

Three files carry version numbers and must agree when a release changes them:

- `package.json` and `package-lock.json`: the console version (UI).
- `src/version.js`: the `version` constant shown in the sidebar.
- `agent/__init__.py`: `__version__`, the agent's API version.

The compose files pass `FRONTEND_UI_VER` and `BACKEND_API_VER` to the start-up block, so a version change also updates `docker-compose.yml`. `agent/tests/test_startup_info.py` checks that the compose values equal the two source files.

Tags follow the fleet standard: `ui-vX.Y.Z` for the console and `api-vX.Y.Z` for the agent.

## Service probes

The agent probes each service on the server. The list is `agent/probe_targets.json`, a copy of the base URLs in `src/config/services.js`, because the static console cannot be read by the agent at run time.

To add or change a service:

1. Add or change the entry in `src/config/services.js` (id, URL, `pingUrl` or `healthUrl`).
2. Make the same change in `agent/probe_targets.json` in the same commit.
3. Run `python -m pytest -q`. `agent/tests/test_probe_targets.py` fails when the ids or base URLs differ.

A service with a custom health check (`healthChecks.custom`) is not probed by the server; it stays in the browser.

Probe results go to the SQL-Hub table `service_probes`. The probe loop is `agent/probes.py` (`ProbeLoop`), started in `agent/app.py`.

## Tests and the rules that apply

- New or changed code needs a test before a release. A test must not call a live service; mark anything that does as `integration`.
- The console's tests are in `tests/` and run with `npm test`. Keep them free of network calls.
- The console's `src/fleet/useFleetHealth.js` and `src/hooks/pingSource.js` are covered by `tests/fleetHealth-server.test.mjs` and `tests/pingSource.test.mjs`.

## Adding a start-up field

The start-up block is `agent/startup.py` (`STARTUP_FIELDS`, `startup_block`). The Nginx side is `nginx/11-startup-info.sh`. Both must print the same labels. `agent/tests/test_startup_info.py` checks the labels, the `-` fallback and the Pi overlay.
