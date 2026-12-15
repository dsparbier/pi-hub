---
artefact: verify
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 2
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: verify-v1.md
based_on: ["build-v2.md"]
created: 2026-12-15T11:34:00Z
agent: claude-code
device: ubuntu-wsl
---

# Verify (run 2): [145] Backg ground monitoring for real monitoring

Verifies the rework in build-v2.md (history returns the newest rows) on top of 9965481. Verify v1 failed on the code review finding.

## Test gate
- Command: `~/.claude/scripts/pytest-gate.sh agent 0.6.1`
- Mode: the gate ran the agent suite in full for this run.
- Result: pass. 133 passed, 2 skipped (live probe, integration, skipped by default). Coverage in the report.
- UI: `npm test` 49 passed, 0 failed. `npm run lint` 0 errors, 1 warning (pre-existing).
- Report: `agent/test-reports/pytest-0.6.1.txt`

## Planned test cases
Same as verify-v1.md (T1 to T8). T3 now also covers the newest-rows case: `agent/tests/test_probes_db.py::test_history_cap_keeps_the_newest_rows` passes.

## Acceptance criteria
| # | Criterion | Evidence |
|---|---|---|
| 1 | Status and latency at the interval, no browser | `test_probes.py` loop and online tests |
| 2 | Refused offline, timeout timeout, loop continues | `test_probes.py` failure-path tests |
| 3 | Status and history routes, read key required, history returns the range | `test_routes_services.py` and `test_probes_db.py::test_history_cap_keeps_the_newest_rows` (newest 1000 rows returned, verified in the gate) |
| 4 | Retention | `test_probes_db.py::test_retention_deletes_rows_older_than_probe_retention_days` |
| 5 | Probe list matches services.js | `test_probe_targets.py::test_probe_list_matches_services_js` |
| 6 | UI server result with browser fallback | `tests/pingSource.test.mjs` |
| 7 | PROBE_ENABLED=false | Route and config tests. Lifespan branch still untested (minor, recorded). |
| 8 | No live service needed | Live test marked integration |

## Stub check
- Result: pass
- Stubs checked: none
- Problems: None

## Code review
Reviewed the rework diff (`agent/probes.py` `probe_history`, `agent/tests/test_probes_db.py`).
- `probe_history` selects `ORDER BY ts DESC LIMIT ?` and reverses the result. The rows are the newest HISTORY_LIMIT in the range, returned oldest first, which matches the route's documented shape. The empty-range case returns an empty list.
- The new test fails on the old query (the last ts would be 1000), so it guards the defect.
- No other finding. The minor items from verify-v1.md are unchanged and are not part of this rework.

## Outcome
- **Pass.** DEV-Hub test result recorded as pass (environment: dev, suite pytest-gate, run ref `agent/test-reports/pytest-0.6.1.txt`).
- Proceeds to Package.
