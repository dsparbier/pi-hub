---
artefact: verify
item: bug-159
ref: "[159] Health refresh interval/timeout/local-domain settings are stored but never applied"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["build-v1.md"]
created: 2026-12-15T07:52:08Z
agent: claude-code
device: ubuntu-wsl
---

# Verify: [159] Health refresh interval/timeout/local-domain settings are stored but never applied

## Test gate
- Command: `npm test` (`node --test tests/*.test.mjs`). This is a JS repo, so the fleet `pytest-gate.sh` does not apply, as in 103.
- Mode: full. The JS suite is small (37 tests).
- Result: pass. 37 tests, 37 pass, 0 fail. `npm run build` passes. `npm run check:keys` passes.
- Report: `_dev/bug-159/test-run.txt`

## Planned test cases
| # | Test | Result |
|---|---|---|
| T1 | `tests/health-settings.test.mjs::defaults: an empty config gives a 30000 ms refresh and a 5000 ms timeout` | Pass |
| T2 | `tests/health-settings.test.mjs::saved values are used` | Pass |
| T3 | `tests/health-settings.test.mjs::a refresh of 0 means Off: it stays 0 and is not replaced by the default` | Pass |
| T4 | `tests/health-settings.test.mjs::invalid saved values fall back to the defaults (failure path)` | Pass |
| T4 (timeout) | `tests/health-settings.test.mjs::a zero or negative timeout is not usable and falls back to the default` | Pass |
| T5 | `tests/health-settings.test.mjs::localDomain is gone from Settings and the stored defaults` | Pass |

## Acceptance criteria
| # | Criterion | Evidence |
|---|---|---|
| 1 | Console polls at the saved refresh interval; 30 s with no saved value | `FleetConsole` passes `intervalMs` into `useFleetHealth`, and `App` passes `healthPollSettings(config)`. T1 and T2 check the values. Read in review. |
| 2 | Off (0) stops polling; one check on load, no loop | `useFleetHealth` returns before `setInterval` when `intervalMs` is 0. T3 checks the value 0. Read in review. |
| 3 | Request timeout is the saved `healthTimeoutMs`; 5 s by default | `probeService` passes `timeoutMs` to `fetchJSON` and `pingNoCors`; the hard-coded 6000 is removed. T1, T2 and the timeout test check the values. Read in review. |
| 4 | Invalid saved values fall back to defaults | T4 and the timeout test. |
| 5 | Local Domain gone from Settings and the defaults | T5 (source scan). `npm run build` passes. |
| 6 | `npm test` and `npm run build` pass | Both pass (see Test gate). |

**Residual check (not automated).** The live polling interval and the timeout behaviour on the real console are not exercised here, and this environment has no browser. They are checked in the live Validate stage after deploy. The visible change to check: the default interval is now 30 s, not 20 s.

## Stub check
- Result: pass
- Stubs checked: none. The item has no stubs (`$DC stubs <dir> --phase verify`, exit 0).
- Problems: None

## Code review
Review of the diff (`src/config/healthSettings.js`, `src/fleet/useFleetHealth.js`, `src/fleet/FleetConsole.jsx`, `src/App.jsx`, `src/components/Settings.jsx`, `src/hooks/useConfig.js`, `tests/health-settings.test.mjs`):
- `useFleetHealth`: the effect reruns when `timeoutMs` changes, because `run` depends on it. That makes one extra check when the setting changes. Acceptable, and the stated behaviour.
- `intervalMs` 0: the effect returns before `setInterval`, so no tight loop. Checked.
- Hook order is unchanged. No new early return in components.
- `FleetConsole` defaults (30000, 5000) match the stored defaults, so a render with no props behaves the same as with saved defaults.
- Stored `localDomain` values from older saves remain in `ph-config` and are ignored. Noted in the build log.

Findings: none needing a code change.

## Outcome
- Result: pass, with the residual check (live polling and timeout) deferred to Validate.
- DEV-Hub test result recorded below (environment: dev).
