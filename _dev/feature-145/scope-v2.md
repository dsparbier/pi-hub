---
artefact: scope
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 2
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: scope-v1.md
based_on: ["scope-v1.md"]
created: 2026-12-15T04:47:46Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [145] Backg ground monitoring for real monitoring

## Answers that shape this version
- **Q1 (a):** server-side background probes in `pi-hub-agent`, stored in SQL-Hub, read by the UI. Monitoring runs with no browser open.
- **Q2 (a):** the agent keeps its own list of services to probe, in its config, kept in step with `src/config/services.js`. A test fails when the two drift.

## Problem or goal
Service health is checked only from the browser, and only when the user asks (`src/hooks/useHealthCheck.js:probe`). Nothing is monitored when no tab is open, and no history is kept. The goal is for `pi-hub-agent` to probe each registered HTTP service in the background at a set interval, store each result in SQL-Hub, and show the results and history in the UI. The browser probe stays as a fallback when the agent is unreachable.

## Current state (as-is)
- `src/config/services.js` holds 18 services, each with `id`, `url` and optional `healthChecks.custom`. All `url` values are plain `http://` targets.
- `src/hooks/useHealthCheck.js:probe` runs `fetch(url, { mode: 'no-cors' })` in the browser with a 6 s timeout. Results are React state only.
- `agent/collector.py:Collector` runs three asyncio loops (host 15 s, containers 30 s, retention and rollups), started in `agent/app.py`.
- `agent/db.py` has the SQL-Hub backend (`SqlHubDatabase`) and the local test backend (`Database`), with `execute`, `query` and `get_meta`. Retention and rollups are in `agent/downsample.py` and `Collector._run_retention`.
- `agent/config.py` holds the agent's settings from the environment.
- No probe of HTTP services exists on the server. No alerting exists.

## In scope
- **Probe list.** `agent/probe_targets.json` holds `{id, url}` for each of the 18 services, checked in. `agent/tests/test_probe_targets.py` fails if it differs from `src/config/services.js` (ids and `url` values). That is how the list is kept in step (Q2).
- **Probe loop.** `agent/probes.py`: an asyncio loop started by `agent/app.py`. Every `cfg.probe_interval_s` (default 60 s) it probes each target with a HEAD request and a timeout (default 6 s), at most `cfg.probe_concurrency` at once (default 4). Each result is `{service_id, ts, status: online|offline|timeout, latency_ms, http_status}`.
- **Storage.** A new table `service_probes` in SQL-Hub (through `agent/db.py`, both backends). Retention: the existing prune task deletes rows older than `cfg.probe_retention_days` (default 14). Hourly rollups are not needed for this item.
- **Routes.** `GET /api/services/status` (latest result per service) and `GET /api/services/{id}/history?from&to` (rows in a range). Both are read tier (`require_read`). Routes in `agent/routes_services.py`, registered in `agent/app.py`.
- **Config.** `PROBE_ENABLED` (default `true`), `PROBE_INTERVAL_S`, `PROBE_TIMEOUT_S`, `PROBE_CONCURRENCY`, `PROBE_RETENTION_DAYS`. Added to `agent/config.py`, `docker-compose.yml` and `.env.example` with their defaults.
- **UI.** `src/hooks/useHealthCheck.js` reads `/agent/api/services/status` first. When the agent is reachable and has a result for the service, the panel shows the server result and its time. When the agent is unreachable or has no result, the existing browser probe runs as before, and the panel says so.
- **Docs.** `docs/AGENT.md`: a section on background probes, the routes and the config.

## Out of scope
- Alerting and notifications, including the Navbar bell ([157]). Separate item if wanted.
- Widgets and the Phase 2 placeholder system ([155], [156]).
- Probing with the `healthChecks.custom` entries. Those stay browser-side in this item; the server probes each service's base `url` only. Recorded as a follow-up.
- Changing the registry format in `src/config/services.js`.

## Acceptance criteria
<!-- Written to DEV-Hub at step 7 of Scope. -->
1. With no browser open, the agent records a status and latency for each probe target at `PROBE_INTERVAL_S` (test with a fake HTTP target and a fake clock or short interval).
2. A target that refuses the connection is recorded as `offline`; one that exceeds the timeout is recorded as `timeout`. The loop keeps running for the other targets (failure-path tests).
3. `GET /api/services/status` returns the latest result for each service, and `GET /api/services/{id}/history` returns the rows in the range. Both refuse a call without a read key (tests).
4. Rows older than `PROBE_RETENTION_DAYS` are deleted by the prune task (test).
5. `agent/probe_targets.json` matches `src/config/services.js` for ids and base urls; the test fails on drift (test).
6. The UI shows the server result when the agent is reachable and falls back to the browser probe when it is not (test of the selection logic, no live service).
7. With `PROBE_ENABLED=false` the loop does not start and the status route reports that probing is off (test).
8. No test needs a live service. A live-probe integration test is marked `integration` and skipped by default.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Probe list | `agent/probe_targets.json` (new), `agent/tests/test_probe_targets.py` (new) | Checked-in list and drift test |
| Probe loop | `agent/probes.py` (new), `agent/app.py` | Loop started and stopped with the app |
| Storage | `agent/db.py` (table and insert/query), `agent/downsample.py` or `agent/collector.py` (prune rule) | New table, retention |
| Routes | `agent/routes_services.py` (new), `agent/app.py` | Status and history routes |
| Config | `agent/config.py`, `docker-compose.yml`, `.env.example` | `PROBE_*` settings |
| UI | `src/hooks/useHealthCheck.js`, `src/components/HealthPanel.jsx` | Server result first, browser fallback |
| Docs | `docs/AGENT.md` | Background probes section |
| Version | `agent/__init__.py` | 0.5.0 to 0.6.0 (minor) |
| UI version | `package.json`, `src/version.js` | Minor bump, as the UI changes |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| SQL-Hub storage | SQL-Hub (existing) | available | `agent/db.py` SqlHubDatabase | Probe history | use |
| The 18 services' `url` values | Each fleet service | available | The `url` in `src/config/services.js` | What is probed | use |

No pending or unknown dependency.

## Constraints and fleet rules that apply
- Data is stored in SQL-Hub, not a local file (`~/projects/CLAUDE.md`, SQL data source default).
- The agent talks to the services over HTTP only, with no shared Docker network.
- Keys stay on the server. The UI reads the agent through the console proxy (bug-928, Mode A).
- Tests run without live services. The probe tests use a local fake HTTP server.
- A probe of a service that is down is normal. It is recorded, never raised as an error in the agent.
- UI and API versioning: the UI bumps minor (its interface changes), the agent bumps minor (new routes and table).

## Risks
- **Load.** Eighteen probes every 60 s, four at a time, is light. A slow service ties up one slot until the timeout. Mitigation: the concurrency cap and the timeout.
- **Drift.** The probe list is a copy of the registry. Mitigation: the drift test, which fails the gate when they differ.
- **Disagreement.** The server and browser can show different states. Mitigation: the panel labels which one it shows.
- **Custom checks.** `healthChecks.custom` are not server-probed in this item, so those panels still need the browser. Recorded as a follow-up.
- **Storage growth.** 18 rows every minute is about 26,000 rows a day. Mitigation: 14-day retention.

## Questions
- None open. Q1 and Q2 are answered.
