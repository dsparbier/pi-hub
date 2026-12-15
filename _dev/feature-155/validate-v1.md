---
artefact: validate
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 1
status: final            # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["deploy-v1.md"]
created: 2026-12-15T07:10:15Z
agent: claude-code
device: ubuntu-wsl
---

# Validate: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## Live checks
| Check | Expected | Actual | Result |
|---|---|---|---|
| Health (console) | 200 | 200 at `http://127.0.0.1:31106/` on pi-hub.local | PASS |
| Version | UI 1.9.1 | `1.9.1` present in the served JS bundle; agent 0.6.0 in its start-up log | PASS |
| Logs (no crash loop) | restart count 0, no errors | pi-hub restarts 0, pi-hub-agent restarts 0; agent log tail has no errors | PASS |
| Frontend | 200 | 200 | PASS |
| Agent route (new in feature-145) | 200 with server probe results | `/agent/api/services/status` 200, JSON with `enabled: true` and per-service results | PASS |

## Acceptance criteria on live
| # | Criterion | How checked | Result |
|---|---|---|---|
| 1 | `WidgetPlaceholder.jsx` and its CSS are removed | No `WidgetPlaceholder` or `PhaseBadge` strings in the served bundle, no `Phase 2` text in the bundle, no placeholder-named asset | PASS |
| 2 | Guard test passes, and fails on a violation or restored file | Run on the release commit at Build and Verify (`tests/no-dead-placeholder.test.mjs`, 5 of 5) | PASS (repo check, not live) |
| 3 | `npm test` and `npm run build` pass | Verify: npm test 27/27; build exit 0 | PASS (repo check) |
| 4 | `docs/UI_MANIFEST.md` no longer lists `WidgetPlaceholder` | Committed in `a0d0cb7`; grep finds nothing in `src` or `docs` | PASS (repo check) |
| 5 | `WidgetPanel.jsx`, `WidgetEditor.jsx`, `useWidgetConfig.js` unchanged | Not in the release diff | PASS (repo check) |

Checks 2 to 5 cannot be run on the live service. They were checked on the release commit, and the live bundle matches the release.

## Issues found
- None.

## Outcome
- Pass. The live service runs UI 1.9.1 at `c320525`, with the acceptance criteria met on live where they can be checked live.
- Recorded in DEV-Hub as a production test result. The item is moved to `deployed` (see below).
