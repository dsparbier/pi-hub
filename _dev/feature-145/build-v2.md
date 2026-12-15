---
artefact: build
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 2
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["build-v1.md", "verify-v1.md"]
created: 2026-12-15T11:26:13Z
agent: claude-code
device: ubuntu-wsl
---

# Build log (rework 1): [145] Backg ground monitoring for real monitoring

Rework after Verify v1 failed. Verify's code review found that `probe_history` returned the oldest 1000 rows of a range, not the newest.

## Steps done
| Change | Files | Notes |
|---|---|---|
| Newest rows for history | agent/probes.py | `probe_history` now selects `ORDER BY ts DESC LIMIT`, then returns the rows oldest first. Rows beyond HISTORY_LIMIT are the oldest and are dropped. |
| Regression test | agent/tests/test_probes_db.py | `test_history_cap_keeps_the_newest_rows`: 1100 rows, the newest (ts 1100) is present, the oldest 100 are dropped, order ascending. |
| Version | agent/__init__.py, docs/AGENT.md, docs/Project-Tracker.md | Agent 0.6.0 -> 0.6.1 (patch). 0.6.0 is on origin/main, so the fix is a new patch. |

## Tests written
| Test | Plan case | Result locally |
|---|---|---|
| agent/tests/test_probes_db.py::test_history_cap_keeps_the_newest_rows | T3 (history), criterion 3 | pass (fails on the old query: last ts would be 1000) |

## Stubs built
None.

## Deviations from the plan
None. The fix is the one recorded as finding 1 in verify-v1.md.

## Findings outside this item
- Still open from verify-v1.md, not fixed here (minor): no primary key on `service_probes`; the lifespan branch for `PROBE_ENABLED=false` is untested.
