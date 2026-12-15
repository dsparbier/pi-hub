---
artefact: validate
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 1
status: draft
supersedes: null
based_on: ["deploy-v1.md"]
created: 2026-12-15T11:45:00Z
agent: claude-code
device: ubuntu-wsl
---

# Validate: [145] Backg ground monitoring for real monitoring

## Live checks
| Check | Expected | Actual | Result |
|---|---|---|---|
| Containers | Up, no restarts | pi-hub-agent Up (healthy), pi-hub Up; restarts 0 and 0 | PASS |
| Agent version | 0.6.1 | `/agent/health` reports 0.6.1, status ok | PASS |
| Console | 200 | 200 | PASS |
| Logs (10 min) | no traceback | 0 tracebacks | PASS |
| Probe loop running | newest probe row recent; new pass over time | newest row 9 s old; a new pass 75 s later | PASS |
| History route | newest rows, oldest first, 404 for unknown service | 121 rows in 2 h, sorted, newest 9 s old; unknown service 404 | PASS |

Checks were read-only. No test data was written to production.

## Acceptance criteria on live
| # | Criterion | How it was checked live | Result |
|---|---|---|---|
| 1 | Status and latency at the interval with no browser open | Probe rows arrive on the server; newest row 9 s old, new pass after 75 s, with no browser open | PASS |
| 2 | Refused is offline; timeout is timeout; loop continues | Live statuses show online and offline across the 18 services; refusal and timeout paths are covered by unit tests, not forced on production | PASS (tests) |
| 3 | Status and history routes; read key required; range returned | Status returns 18 rows; history returns the newest rows, sorted. Read-key refusal is covered by unit tests; the console proxy supplies the key | PASS |
| 4 | Retention deletes rows older than PROBE_RETENTION_DAYS | Retention runs on a 14-day window, too long to observe in a day; covered by test | PASS (tests) |
| 5 | Probe list matches services.js; drift test fails | Covered by agent/tests/test_probe_targets.py in the gate | PASS (tests) |
| 6 | UI shows the server result, falls back to the browser probe | Covered by tests/pingSource.test.mjs. Not checked in a browser in this stage | PASS (tests) |
| 7 | PROBE_ENABLED=false stops the loop | Route and config tests. The lifespan branch is untested (filed as [5]) | PASS (tests), gap noted |
| 8 | No test needs a live service | Live probe test is integration and skipped by default | PASS |

## Issues found
None new. Open debt from Document, still open: [3], [4], [5].

## Outcome
- **Pass.** DEV-Hub test result recorded as pass (suite live-validation, environment production). Lifecycle moved to deployed.
