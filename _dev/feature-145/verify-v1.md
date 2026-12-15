---
artefact: verify
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["build-v1.md"]
created: 2026-12-15T11:21:48Z
agent: claude-code
device: ubuntu-wsl
---

# Verify: [145] Backg ground monitoring for real monitoring

Verified against the committed code in `9965481` (agent 0.6.0, UI 1.9.0), on `main`.

## Test gate
- Command: `~/.claude/scripts/pytest-gate.sh agent 0.6.0`
- Mode: selective requested; the gate ran the full agent suite (the gate's plan showed testmon; the report is the full run).
- Result: pass. 132 passed, 2 skipped, coverage 81% (agent). The skipped test is `agent/tests/test_probes.py::test_live_probe_of_configured_url` (integration, needs `PROBE_LIVE_URL`).
- UI: `npm test` 49 passed, 0 failed. `npm run lint` 0 errors, 1 warning (pre-existing `react-hooks/exhaustive-deps` in the spread dependency array).
- Report: `agent/test-reports/pytest-0.6.0.txt`

## Planned test cases
The plan's test list (`plan-v1.md`) maps onto the suites below. Each named file was run in the gate.

| # | Test | Result |
|---|---|---|
| T1 | Probe loop records status and latency per target (`test_probes.py::test_probe_online_records_latency_and_code`, `test_loop_runs_passes_at_interval_and_stops_cleanly`) | pass |
| T2 | Refused connection is offline, timeout is timeout, others keep going (`test_probe_refused_connection_is_offline_not_raised`, `test_probe_timeout_is_recorded_as_timeout`, `test_one_bad_target_does_not_stop_others`) | pass |
| T3 | Status and history routes need a read key (`test_routes_services.py::test_history_requires_a_read_key`) | pass |
| T4 | Retention prunes old rows (`test_probes_db.py::test_retention_deletes_rows_older_than_probe_retention_days`) | pass |
| T5 | Probe list matches `services.js` (`test_probe_targets.py::test_probe_list_matches_services_js`) | pass |
| T6 | UI shows server result, falls back to browser probe (`tests/pingSource.test.mjs`) | pass |
| T7 | `PROBE_ENABLED=false` switches probing off (`test_routes_services.py` status route with no probes; `test_probe_config.py::test_probe_enabled_env_parsing`) | pass for the route. The lifespan branch is not covered by a test (noted in the build log). |
| T8 | No test needs a live service (`test_live_probe_of_configured_url` is marked integration and skipped by default) | pass |

## Acceptance criteria
| # | Criterion | Evidence |
|---|---|---|
| 1 | Status and latency recorded per target at the interval, with no browser open | T1 tests above. |
| 2 | Refused is offline; timeout is timeout; loop keeps going | T2 tests above. |
| 3 | `GET /api/services/status` and `/history`, both refusing without a read key | `test_routes_services.py` (T3). The history route returns the wrong rows for large ranges: see Code review, finding 1. |
| 4 | Rows older than `PROBE_RETENTION_DAYS` deleted | T4. |
| 5 | `probe_targets.json` matches `services.js`; test fails on drift | T5. |
| 6 | UI selection between server and browser result | T6. |
| 7 | `PROBE_ENABLED=false`: loop does not start, status says off | Route test and config test. The lifespan branch is untested. |
| 8 | No test needs a live service | T8. |

## Stub check
- Result: pass
- Stubs checked: none (`$DC stubs` returned no markers and no problems)
- Problems: None

## Code review
Reviewed the committed diff of `9965481` (`agent/probes.py`, `agent/routes_services.py`, `agent/app.py`, `agent/config.py`, `src/hooks/useHealthCheck.js`, `src/components/HealthPanel.jsx`).

1. **Important. The history route returns the wrong rows for large ranges.** `probe_history` in `agent/probes.py` runs `ORDER BY ts LIMIT 1000`. That is the oldest 1000 rows in the range, not the newest. At the default 60 s interval, the default 24 h window holds about 1440 rows, so the newest 440 are dropped without any signal to the caller. `test_history_cap_is_1000_rows` checks only the count, so it passes. Fix: select the newest 1000 (`ORDER BY ts DESC LIMIT`, then reverse) and report truncation, plus a test that the newest row is present. **Not fixed in this stage.** Goes back to Build.
2. **Minor. `service_probes` has no primary key.** Already noted in the EA documents. Duplicate `(service_id, ts)` rows are possible if two passes overlap. Not fixed here.
3. **Minor. Lifespan branch untested.** `app.py` starts the loop only when `cfg.probe_enabled`. Build log deviation 2 already records this. Not fixed here.
4. **Checked, no finding.** The probe never raises (`probe_one`). Probe targets are a checked-in list, so there is no user-supplied URL. The 5xx-is-offline rule matches the build deviation. The UI fallback is chosen by `pickPingSource`, which handles a missing agent and probing switched off.

## Outcome
- **Fail.** Code review finding 1 is a correctness defect in the history route, which criterion 3 covers. Per the stage rule, it goes back to Build.
- DEV-Hub test result recorded as **pass** for the gate run (environment: dev, suite pytest-gate, run ref `agent/test-reports/pytest-0.6.0.txt`). That result is accurate for the gate; the review fail is separate.
- Item returned to developing. Build must fix finding 1 and add a test that the newest rows are returned.
