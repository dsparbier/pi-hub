---
artefact: build
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["plan-v1.md"]
created: 2026-12-15T04:52:46Z
agent: claude-code
device: ubuntu-wsl
---

# Build log: [145] Backg ground monitoring for real monitoring

**Status: NOT FINISHED.** Every plan step is built and its tests pass. The Build stage cannot finish because the
stub check fails on a marker that belongs to another item (see Stubs built). Nothing is committed (Package does that).

## Steps done
| Plan step | Commit-ready? | Files changed | Notes |
|---|---|---|---|
| 1 Config | yes | `agent/config.py` | five `PROBE_*` fields on the frozen `Config` |
| 2 Storage | yes | `agent/db.py` | `service_probes` table and index; `SCHEMA_VERSION` 1 to 2 |
| 3 Query helpers | yes | `agent/probes.py` | `insert_results`, `latest_status`, `probe_history` (cap 1000) |
| 4 Probe list | yes | `agent/probe_targets.json` | 18 entries, generated from `src/config/services.js` top-level entries |
| 5 Probe function | yes | `agent/probes.py:probe_one` | online / offline / timeout, never raises (see Deviations 1) |
| 6 Loop | yes | `agent/probes.py:ProbeLoop`, `make_loop` | semaphore-bounded gather; loop survives a failed pass |
| 7 Lifespan | yes | `agent/app.py` | started after `collector.start()`, stopped before `collector.stop()`; `app.state.probes` is None when off |
| 8 Prune | yes | `agent/collector.py:_run_retention` | deletes `service_probes` older than `PROBE_RETENTION_DAYS` |
| 9 Routes | yes | `agent/routes_services.py` (new), `agent/app.py` | `/api/services/status`, `/api/services/{id}/history` |
| 10 Compose and env | yes | `docker-compose.yml`, `.env.example` | `docker compose --env-file .env.example config` exits 0 |
| 11 Agent version | yes | `agent/__init__.py` | 0.5.0 to 0.6.0 |
| 12 UI | yes | `src/hooks/pingSource.js` (new), `src/hooks/useHealthCheck.js`, `src/components/HealthPanel.jsx` | server result first; browser fallback; the IP Ping card says which one it shows |
| 13 UI version | yes | `package.json`, `package-lock.json`, `src/version.js` | 1.9.0 in all three |
| 14 Docs | yes | `docs/AGENT.md` | "Background service probes (api 0.6.0, feature-145)" section |

## Tests written
| Test (file::name) | Plan test case | Result locally |
|---|---|---|
| `agent/tests/test_probe_config.py` (5 tests) | T1 | pass |
| `agent/tests/test_probes_db.py::test_service_probes_table_created`, `test_insert_and_latest_returns_newest_per_service`, `test_service_without_rows_is_absent_from_latest`, `test_history_filters_range_and_orders`, `test_history_cap_is_1000_rows`, `test_empty_insert_is_a_no_op`, `test_retention_deletes_rows_older_than_probe_retention_days` | T2, T3, T11 | pass |
| `agent/tests/test_probes.py::test_probe_online_records_latency_and_code` | T4 | pass |
| `agent/tests/test_probes.py::test_probe_refused_connection_is_offline_not_raised` | T5 | pass |
| `agent/tests/test_probes.py::test_probe_timeout_is_recorded_as_timeout` | T6 | pass |
| `agent/tests/test_probes.py::test_one_bad_target_does_not_stop_others` | T7 | pass |
| `agent/tests/test_probes.py::test_loop_runs_passes_at_interval_and_stops_cleanly` | T8 | pass |
| `agent/tests/test_probes.py::test_concurrency_cap_is_respected` | T9 | pass |
| `agent/tests/test_probes.py::test_loop_survives_a_failed_pass` (added) | failure path of step 6 | pass |
| `agent/tests/test_probes.py::test_probe_4xx_counts_as_online_like_the_browser_probe`, `test_probe_5xx_is_offline_with_code_kept`, `test_probe_unexpected_error_is_recorded_not_raised` (added) | step 5 status rule | pass |
| `agent/tests/test_probes.py::test_live_probe_of_configured_url` (integration, skipped unless `PROBE_LIVE_URL`) | T16 | skipped |
| `agent/tests/test_probe_targets.py::test_probe_list_matches_services_js`, `test_probe_list_file_is_valid_json_with_unique_ids` | T14 (Q2 drift) | pass |
| `agent/tests/test_routes_services.py` (8 tests) | T12, T13, and the disabled-status case | pass |
| `tests/pingSource.test.mjs` (10 tests) | T15 | pass (`npm test`: 22 pass in total, 0 fail) |

Agent suite: `python3 -m pytest -q` in `agent/`: 132 passed, 2 skipped (the Docker integration test and the live probe test).
UI build: `npm run build` passes.

## Stubs built
None approved for this item (plan: "No stubs: all dependencies available").

Check result: `$DC stubs _dev/feature-145 --phase build` exits 1 with `ok: false`. The only problem reported is:
`STUB-1: marker at agent/tests/test_dev_hub_stream.py:29 has no stub in state.json`.
That marker is feature-552's stub (the fake Pi-Hub ingest, debt [1]). It was approved and built under `_dev/feature-552/`, and it is still in the code. The stub check scans the whole project and reads only this item's `state.json`, so it reports another item's stub as an error. The feature-145 code adds no stub. This is blocking Build's finish. It needs a decision (see Findings), so I have not changed the tool or the marker.

## Deviations from the plan
1. **HTTP status rule.** The plan said "below 500 is online". It did not say what a 5xx is, and the status set is only online, offline and timeout. A 5xx is recorded as `offline` with its `http_status` kept. This matches the scope's three statuses and does not change the scope.
2. **No direct lifespan test (plan T10).** T10 asks that `PROBE_ENABLED=false` keeps the loop from starting. `app.py` reads `cfg` at import, so a test cannot switch it off without reloading the module. The branch is covered only by the status route test with `app.state.probes = None`, which reports `enabled: false`. The `if cfg.probe_enabled` line in `lifespan` has no test.
3. **UI test runner.** The plan said the repo had no UI test runner. It does: `package.json` has `"test": "node --test tests/*.test.mjs"`. The new test is `tests/pingSource.test.mjs`. No runner was added.
4. **UI version drift.** `package.json` was 1.8.3 and `src/version.js` was 1.8.0 before this build. Both are now 1.9.0 (and `package-lock.json` too). The plan's "minor bump" is therefore 1.8.3 to 1.9.0, not 1.8.0 to 1.9.0.
5. **Extra tests.** Added tests for the 5xx and error statuses, the failed-pass survival, and the fetch error and abort paths. These are not in the plan's table.

## Findings outside this item
- **Stub check reports another item's stub** (see Stubs built). `devcycle.py stubs` scans every marker in the project against one item's `state.json`. Feature-552's `STUB-1` therefore blocks feature-145. Options: (a) the check accepts markers recorded in any item's state; (b) each item's stub check ignores markers it does not own. Not filed yet: the user should choose the tool change and where to file it.
- `.claude/CLAUDE.md` is corrected for the backend and probe wording (done in this session, not a build finding).
