---
artefact: build
item: bug-159
ref: "[159] Health refresh interval/timeout/local-domain settings are stored but never applied"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["brief-v1.md"]
created: 2026-12-15T07:51:00Z
agent: claude-code
device: ubuntu-wsl
---

# Build log: [159] Health refresh interval/timeout/local-domain settings are stored but never applied

## Steps done
| Plan step | Commit-ready? | Files changed | Notes |
|---|---|---|---|
| 1. Pure settings function | Yes | `src/config/healthSettings.js` (new) | `healthPollSettings(config)`: defaults 30000 / 5000; 0 refresh is Off; invalid values fall back. |
| 2. Thread the timeout through the hook | Yes | `src/fleet/useFleetHealth.js` | `fetchJSON`, `pingNoCors` and `probeService` take `timeoutMs`. The hard-coded 6000 is gone. `useFleetHealth(services, intervalMs, timeoutMs)`. With interval 0 it checks once and sets no interval. |
| 3. Console takes the settings | Yes | `src/fleet/FleetConsole.jsx`, `src/App.jsx` | `FleetConsole` takes `intervalMs` and `timeoutMs` props (defaults 30000 and 5000). `App` passes `healthPollSettings(config)` to the active view. |
| 4. Remove Local Domain | Yes | `src/components/Settings.jsx`, `src/hooks/useConfig.js` | Field removed from Settings. `localDomain` removed from the defaults. |
| 5. Tests | Yes | `tests/health-settings.test.mjs` (new) | Six tests (below). |

## Tests written
| Test (file::name) | Brief test case | Result locally |
|---|---|---|
| `tests/health-settings.test.mjs::defaults: an empty config gives a 30000 ms refresh and a 5000 ms timeout` | T1 | Pass |
| `tests/health-settings.test.mjs::saved values are used` | T2 | Pass |
| `tests/health-settings.test.mjs::a refresh of 0 means Off: it stays 0 and is not replaced by the default` | T3 | Pass |
| `tests/health-settings.test.mjs::invalid saved values fall back to the defaults (failure path)` | T4 | Pass |
| `tests/health-settings.test.mjs::a zero or negative timeout is not usable and falls back to the default` | T4 (timeout) | Pass |
| `tests/health-settings.test.mjs::localDomain is gone from Settings and the stored defaults` | T5 | Pass |

On the old code the tests cannot run: `src/config/healthSettings.js` did not exist, so the import fails. The T5 scan would also fail on the old code, since `localDomain` was present.

Full suite: `npm test` gives 37 tests, 37 passing (31 before plus 6). `npm run build` succeeds.

## Stubs built
None. The brief has no stubs.

Check result: not applicable.

## Deviations from the plan
- The brief says the interval is "0 means no polling" (its criterion 2). The implementation checks once on load, then stops, as the brief criterion says. This is the same behaviour; noted here so Verify checks it.
- The `useFleetHealth` default interval changed from 20000 to 30000, following Q1 a and the stored default. This is the visible behaviour change the scope listed as a risk.
- Stored `localDomain` values from older saves stay in `ph-config`. They are merged in and ignored. Nothing clears them. This is acceptable: the key does nothing and is not shown.

## Findings outside this item
- `src/components/Dashboard.jsx` and `src/components/HealthPanel.jsx` are not rendered by the live app and still hard-code the 6 s timeout through `src/hooks/useHealthCheck.js`. Not fixed here (out of scope). To be filed as a separate item if you want it removed.
