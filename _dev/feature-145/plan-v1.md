---
artefact: plan
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["scope-v2.md"]
created: 2026-12-15T04:48:57Z
agent: claude-code
device: ubuntu-wsl
---

# Plan: [145] Backg ground monitoring for real monitoring

## Stubs
No stubs: all dependencies available (scope Dependencies: SQL-Hub storage and the 18 service `url` values, both available).

## Approach
`pi-hub-agent` runs a background asyncio loop (`agent/probes.py:ProbeLoop`, started and stopped from the FastAPI lifespan in `agent/app.py`, next to `Collector`). Every `PROBE_INTERVAL_S` it probes each target in `agent/probe_targets.json` with a HEAD request, at most `PROBE_CONCURRENCY` at a time, and writes one row per target to the new SQL-Hub table `service_probes` through the existing `Database` / `SqlHubDatabase` interface. Retention is handled by the existing retention pass in `Collector._run_retention`, which gets one extra delete for `service_probes`. Two read routes in `agent/routes_services.py` serve the latest status and the history. The UI reads the status route first and keeps the browser probe as the fallback.

Why this shape:
- The probe list is a checked-in JSON file, not a fetch of `services.js` at runtime. The UI build is static, so there is no runtime source for the agent to read; a drift test (`agent/tests/test_probe_targets.py`) keeps the two in step (scope Q2).
- Storage goes through the same `db` layer as the other tables, so both the local SQLite backend (tests, fallback) and SQL-Hub work with no branch in the probe code (fleet default: SQL-Hub).

Rejected alternatives, one line each:
- Probing in the browser on a timer: needs an open tab, so it does not meet "no browser open" (Q1).
- A separate probe container: adds a service and a network path for 18 HEAD requests a minute; the agent already runs background loops.
- Storing history in `localStorage`: not visible to other browsers and not kept by the server.

## Steps
| # | Step | Files / functions | Done when |
|---|---|---|---|
| 1 | Add the `PROBE_*` settings to the frozen `Config` (`probe_enabled`, `probe_interval_s` 60, `probe_timeout_s` 6, `probe_concurrency` 4, `probe_retention_days` 14), each read from its env var with `_bool` / `_int` | `agent/config.py:Config` | `Config()` reads the env defaults; a test sets each env var and checks the value |
| 2 | Add the `service_probes` table to the SQLite `_SCHEMA` and to `_SCHEMA_STATEMENTS` (`ts INTEGER, service_id TEXT, status TEXT, latency_ms INTEGER NULL, http_status INTEGER NULL`, index on `(service_id, ts)`). Bump `SCHEMA_VERSION` | `agent/db.py:_SCHEMA`, `agent/db.py:_SCHEMA_STATEMENTS`, `agent/db.py:SCHEMA_VERSION` | Both backends create the table on connect; the existing schema test still passes |
| 3 | Add `insert_probe_results(db, rows)` and `latest_probes(db)`, `probe_history(db, service_id, ts_from, ts_to)` | `agent/probes.py` (queries use `db.executemany` / `db.query`) | Query helpers return dicts; unit-tested on the SQLite backend |
| 4 | Create the checked-in list `agent/probe_targets.json`: one `{"id", "url"}` per entry in `src/config/services.js` (18 entries, base `url` only, no `healthChecks.custom`) | `agent/probe_targets.json` | File parses and has 18 entries |
| 5 | Write the probe function `probe_one(client, target, timeout_s)` returning `{service_id, ts, status, latency_ms, http_status}` with `status` in `online` / `offline` / `timeout`. Any HTTP status below 500 counts as `online` (same rule as the browser `no-cors` probe). Connection refused or DNS error gives `offline`; a timeout gives `timeout`; both are recorded, never raised | `agent/probes.py:probe_one` | Each status is produced by a fake target in the test |
| 6 | Write `ProbeLoop(db, targets, cfg)` with `start()`, `stop()` and `_run_once()`. `_run_once` probes all targets with an `asyncio.Semaphore(cfg.probe_concurrency)` and gathers with `return_exceptions=True`, so one bad target does not stop the others. `_loop` sleeps `cfg.probe_interval_s` between passes. The HTTP client is the one already in `agent/requirements.txt` | `agent/probes.py:ProbeLoop` | One pass writes one row per target |
| 7 | Start the loop in `lifespan` after `collector.start()` when `cfg.probe_enabled`; stop it before `collector.stop()` in the `finally`. Store it on `app.state.probes` (`None` when disabled) | `agent/app.py:lifespan` | With `PROBE_ENABLED=false` no task is created and `app.state.probes` is `None` |
| 8 | Add the prune: in `Collector._run_retention`, delete `service_probes` rows older than `cfg.probe_retention_days` | `agent/collector.py:_run_retention` | A row 15 days old is deleted; a row 13 days old is kept |
| 9 | Routes: `GET /api/services/status` returns `{"enabled": bool, "services": [{service_id, ts, status, latency_ms, http_status}]}` (latest row per service, or none); `GET /api/services/{id}/history?from=&to=` returns rows in the range, capped at 1000 rows, 404 for an unknown id. Both `Depends(require_read)`, router prefix `/api` | `agent/routes_services.py` (new), `agent/app.py` (`include_router`) | Both routes respond in the tests with the read key; 401 without it |
| 10 | Docker and env files: add the five `PROBE_*` variables with defaults | `docker-compose.yml` (agent service), `.env.example` | `docker compose --env-file .env.example config` exits 0 |
| 11 | Version: agent `0.5.0` to `0.6.0` (new routes and table, minor) | `agent/__init__.py` | `__version__ == "0.6.0"`; `docs/Project-Tracker.md` current version line updated at Package |
| 12 | UI: `useHealthCheck.js` fetches `/agent/api/services/status` once per refresh. If the agent answers with `enabled: true` and a row for this service, the `ping` result is that row (`status`, `latency`, `checkedAt` from `ts`) and is labelled `source: 'server'`. Otherwise the existing browser probe runs and is labelled `source: 'browser'`. The selection is a pure function `pickPingSource(serverRow, agentReachable)` so it can be tested without fetch | `src/hooks/useHealthCheck.js`, `src/components/HealthPanel.jsx` (small label), new `src/hooks/pingSource.js` | Pure function tested; panel shows the label |
| 13 | UI version: `package.json` and `src/version.js` minor bump together (the two must match) | `package.json`, `src/version.js` | Both read the same version |
| 14 | Docs: a "Background probes" section in `docs/AGENT.md` covering the loop, the routes, the `PROBE_*` settings, and the drift rule. Tracker session log entry at Package | `docs/AGENT.md`, `docs/Project-Tracker.md` | Section present |

## Test cases
| # | Test (file::name) | Covers step | Behaviour | Failure path |
|---|---|---|---|---|
| T1 | `agent/tests/test_probe_config.py::test_defaults_and_env` | 1 | Defaults are 60 / 6 / 4 / 14 / true; each env var overrides | Invalid int falls back to default (existing `_int` behaviour) |
| T2 | `agent/tests/test_probes_db.py::test_service_probes_table_created` | 2 | Table exists after connect on SQLite | — |
| T3 | `agent/tests/test_probes_db.py::test_insert_and_latest` | 3 | Latest row per service returned | Service with no rows is absent from the result |
| T4 | `agent/tests/test_probes.py::test_probe_online` | 5 | Fake HTTP server answering 200 gives `online` with latency | — |
| T5 | `agent/tests/test_probes.py::test_probe_offline_refused` | 5 | Closed local port gives `offline`, `latency_ms` None | Recorded, not raised |
| T6 | `agent/tests/test_probes.py::test_probe_timeout` | 5 | Fake server that sleeps longer than the timeout gives `timeout` | Recorded, not raised |
| T7 | `agent/tests/test_probes.py::test_one_bad_target_does_not_stop_others` | 6 | Pass with one refused and one online target writes two rows | Exception from one target is caught |
| T8 | `agent/tests/test_probes.py::test_loop_runs_at_interval` | 6 | Loop with a fake clock / interval 0.05 s writes at least two passes | `stop()` cancels cleanly; no pending-task warning |
| T9 | `agent/tests/test_probes.py::test_concurrency_cap` | 6 | Max concurrent probes never exceed `probe_concurrency` (counter in fake targets) | — |
| T10 | `agent/tests/test_app_probes.py::test_disabled_does_not_start_loop` | 7 | `PROBE_ENABLED=false`: `app.state.probes is None` | — |
| T11 | `agent/tests/test_retention.py::test_service_probes_pruned_after_retention` | 8 | 15-day-old row deleted, 13-day-old row kept | — |
| T12 | `agent/tests/test_routes_services.py::test_status_route_with_read_key` | 9 | Returns latest rows | 401 without key |
| T13 | `agent/tests/test_routes_services.py::test_history_range_and_cap` | 9 | Range filter; 1000-row cap | 404 for unknown service id |
| T14 | `agent/tests/test_probe_targets.py::test_matches_services_js` | 4, 5 (Q2) | ids and base urls match `src/config/services.js` | Drift fails the test (the failure path of the list) |
| T15 | `src/hooks/pingSource.test.js::pickPingSource` (UI runner, see Versioning) | 12 | Server row used when agent reachable and row present | Agent unreachable or no row: browser fallback |
| T16 | `agent/tests/test_probes.py::test_live_probe` marked `integration`, skipped unless `PROBE_LIVE_URL` is set | 5 | Real HTTP to one URL | Skipped by default |

Tests use only local fake HTTP servers and in-memory or temp SQLite. None needs a live service.

## Data, API and config changes
- Table `service_probes` (SQL-Hub and SQLite): `ts`, `service_id`, `status`, `latency_ms`, `http_status`, index `(service_id, ts)`. Schema version bump.
- New routes: `GET /api/services/status`, `GET /api/services/{id}/history`.
- New settings: `PROBE_ENABLED`, `PROBE_INTERVAL_S`, `PROBE_TIMEOUT_S`, `PROBE_CONCURRENCY`, `PROBE_RETENTION_DAYS`.
- New file: `agent/probe_targets.json`.

## Versioning
- API (`agent`): minor, `0.5.0` to `0.6.0`. Files: `agent/__init__.py`. Tag `api-v0.6.0` (via dev-push-tag, component `api`).
- UI: minor bump, `package.json` and `src/version.js` (must match). Tag `ui-v<new>` (component `ui`).
- Both components change, so both are tagged at Package.
- The UI unit runner: the repo has no test runner yet (`.claude/CLAUDE.md`: no framework). Step 12 adds the smallest one needed for `pingSource.test.js` (Node's built-in `node --test`, no new dependency), recorded in the Build deviation log. If that is judged out of scope, T15 cannot run here, and Build must report it as a gap in DEV-Hub rather than leave it untested silently.

## Documentation to update (Document stage)
- `docs/AGENT.md`: Background probes section.
- `docs/Project-Tracker.md`: current version and session log.
- EA artefacts: skipped (see [594]); no architecture change beyond a new internal loop, to be noted in the Document stage.
- `.claude/CLAUDE.md` still says the frontend is "pure static" and names no backend for probes: flag for the user, not changed here.

## Estimate and priority
- Estimate: 5
- Priority: medium

## Risks and rollback
- **Load:** 18 probes a minute, four at a time, each with a 6 s timeout. Light. Mitigation: concurrency cap and timeout.
- **Drift:** the probe list is a copy of the registry. Mitigation: T14 fails the gate.
- **Disagreement:** server and browser can differ. Mitigation: the panel shows the source label.
- **Custom checks:** `healthChecks.custom` stay browser-side (scope follow-up).
- **Storage:** about 26,000 rows a day, bounded by the 14-day retention.
- **Rollback:** set `PROBE_ENABLED=false` (no code change), or revert the commit and re-tag. The table is additive, so reverting the code leaves it harmless.
