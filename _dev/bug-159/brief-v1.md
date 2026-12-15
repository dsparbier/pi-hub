---
artefact: brief
item: bug-159
ref: "[159] Health refresh interval/timeout/local-domain settings are stored but never applied"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T07:55:00Z
agent: claude-code
device: ubuntu-wsl
---

# Brief (fast path): [159] Health refresh interval/timeout/local-domain settings are stored but never applied

## What and why
Settings saves a health refresh interval and a timeout, and the console ignores both: it polls every 20 s with a hard-coded 6 s timeout (`src/fleet/FleetConsole.jsx`, `src/fleet/useFleetHealth.js`). The Local Domain field is saved and never read. Answers: Q1 a (apply the refresh and timeout to the console) and Q2 a (remove Local Domain). The console's default interval becomes 30 s, the stored default. A saved "Off" (0) turns polling off, so it must not run a tight loop.

## Fast-path check
- [x] bug or small enhancement
- [x] a few files, one project
- [x] no schema, public API, architecture or dependency change
- [x] no `pending` or `unknown` dependency (Scope step 3a)
- [x] no open question for the user (Q1 and Q2 answered a and a, 2026-12-15)

## Acceptance criteria
1. The console polls at the saved refresh interval (`healthRefreshMs`); with no saved value it polls every 30 s.
2. A saved refresh of Off (0) stops polling. The console still checks once on load, and does not poll in a loop.
3. The console's request timeout is the saved `healthTimeoutMs`; with no saved value it is 5 s.
4. Invalid saved values (not a number, negative, or a zero timeout) fall back to the defaults.
5. The Local Domain field is gone from Settings, and `localDomain` is removed from the stored defaults.
6. `npm test` and `npm run build` pass.

## Changes
| # | File | Change |
|---|---|---|
| 1 | `src/config/healthSettings.js` (new) | `healthPollSettings(config)` returns `{ intervalMs, timeoutMs }` with the defaults, validation and the Off rule. |
| 2 | `src/fleet/useFleetHealth.js` | Take `timeoutMs` as a parameter and pass it to `fetchJSON`, `pingNoCors` and `probeService`. With `intervalMs` 0, run once and do not set an interval. |
| 3 | `src/fleet/FleetConsole.jsx` | Accept `intervalMs` and `timeoutMs` props (defaults 30000 and 5000) and pass them to `useFleetHealth`. Drop the fixed 20000. |
| 4 | `src/App.jsx` | Pass `healthPollSettings(config)` to the active view as props. |
| 5 | `src/components/Settings.jsx` | Remove the Local Domain `Field` (lines 60-67). |
| 6 | `src/hooks/useConfig.js` | Remove `localDomain` from `DEFAULTS`. |
| 7 | `tests/health-settings.test.mjs` (new) | Tests listed below. |

## Tests
| # | Test (file::name) | Behaviour | Failure path |
|---|---|---|---|
| T1 | `tests/health-settings.test.mjs::defaults: empty config gives 30000 ms interval and 5000 ms timeout` | Returns the defaults. | Not applicable (no input to fail on). |
| T2 | `tests/health-settings.test.mjs::saved values are used` | `{healthRefreshMs: 15000, healthTimeoutMs: 10000}` gives those values. | Not applicable. |
| T3 | `tests/health-settings.test.mjs::refresh of 0 means off` | `healthRefreshMs: 0` gives `intervalMs` 0. | Off is kept as 0, not replaced by the default. |
| T4 | `tests/health-settings.test.mjs::invalid values fall back to defaults` | Strings, NaN, negative refresh, zero or negative timeout each give the default. | Each bad field is checked on its own. |
| T5 | `tests/health-settings.test.mjs::localDomain is gone from Settings and the defaults` | A file scan of `src/components/Settings.jsx` and `src/hooks/useConfig.js` finds no `localDomain` or `Local Domain`. | Fails if either comes back. |

No live services are used. The tests import `src/config/healthSettings.js` and read source files only.

## Estimate
2

## Documentation to update
- `docs/UI_MANIFEST.md`: only if it describes the Settings Health Monitoring controls or the Local Domain field. Check and update in Document.
