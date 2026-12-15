---
artefact: scope
item: bug-159
ref: "[159] Health refresh interval/timeout/local-domain settings are stored but never applied"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T07:49:19Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [159] Health refresh interval/timeout/local-domain settings are stored but never applied

## Problem or goal
Settings has a Health Monitoring section (refresh interval, timeout) and a Local Domain field. They save to `ph-config` but the live console does not use them. The goal is to make each control either work or go, so no control does nothing.

## Current state (as-is)
- The description was written against an older layout. The live app is the fleet shell (`src/App.jsx`, `src/fleet/FleetConsole.jsx`). Its health poll is `useFleetHealth(fleetServices, 20000)` at `src/fleet/FleetConsole.jsx:18`, with `TIMEOUT_MS = 6000` hard-coded at `src/fleet/useFleetHealth.js:6`. It ignores the settings.
- `src/hooks/useConfig.js:23-24` defines the stored defaults: `healthRefreshMs: 30000`, `healthTimeoutMs: 5000`. `src/components/Settings.jsx:76-102` writes them. Nothing reads them.
- `src/components/Settings.jsx:60-67` writes `localDomain` (default `pi-hub.local`, `useConfig.js:22`). Nothing reads it. Service URLs are fixed in `src/config/fleet.js` (`HOST = 'http://pi-hub.local'`).
- `config.hostname` is read only for display, in `src/components/Navbar.jsx:39`.
- `src/components/Dashboard.jsx` and `src/components/HealthPanel.jsx` also hard-code 6000 ms through `src/hooks/useHealthCheck.js:4`. Nothing in the live app imports `Dashboard.jsx`, so they are not on the console path.
- Docs and code disagree: the Settings hints say the interval "polls service health endpoints" and the domain is the "base domain for service URLs". Neither is true today. Trust the code.

## In scope
- Pending Q1 (refresh interval and timeout) and Q2 (local domain). Nothing is changed until both are answered.

## Out of scope
- `src/components/Dashboard.jsx` and `src/components/HealthPanel.jsx`. They are not rendered. Their removal, if wanted, is a separate item.
- `hostname` display in the navbar. It works.

## Acceptance criteria
<!-- Final criteria are written after Q1 and Q2 are answered. -->
1. Pending Q1 and Q2.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Console refresh (Q1 a) | `src/fleet/FleetConsole.jsx`, `src/fleet/useFleetHealth.js` | Read `healthRefreshMs` and `healthTimeoutMs` from config. |
| Settings (Q1 b, Q2 a) | `src/components/Settings.jsx`, `src/hooks/useConfig.js` | Remove controls and the matching defaults. |
| Service URLs (Q2 b) | `src/config/fleet.js` | Build URLs from the configured domain. Only if Q2 is b. |

## Dependencies
None. The change is local to the UI.

| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| None | | | | | |

## Constraints and fleet rules that apply
- Any code change needs an automated test (`npm test`). Q1 a adds one.
- Reference items as `[id] Name`.
- Bugs and features are tracked in DEV-Hub only.

## Risks
- Q1 a changes the console's default interval from 20 s to 30 s, which is visible to users. Mitigation: state it in the plan.
- Q2 b is a larger change to the service registry. Mitigation: it needs its own plan.

## Questions
- Q1: apply the refresh and timeout settings to the console, or remove them (`_dev/bug-159/questions.yaml`).
- Q2: remove the Local Domain field, or make service URLs use it (`_dev/bug-159/questions.yaml`).

## Fast path
not eligible: two open questions (Q1 and Q2). The fast path is ruled out until both are answered.
