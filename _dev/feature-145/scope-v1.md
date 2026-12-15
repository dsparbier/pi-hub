---
artefact: scope
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T04:46:35Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [145] Backg ground monitoring for real monitoring

## Problem or goal
The DEV-Hub item has no description and no acceptance criteria, and its title is garbled ("Backg ground"). It sits in epic [6] pi-hub delivery, next to the unbuilt widget and notification items ([155], [156], [157]). The likely meaning, from the code and the docs: today a service's health is checked only in the browser, and only when the user asks. Monitoring stops when no browser tab is open. "Real monitoring" would mean checks that run on the server, in the background, keep their results, and show history. This reading is not confirmed. Question Q1 asks.

## Current state (as-is)
- `src/hooks/useHealthCheck.js:probe` sends a `fetch()` from the browser with `mode: 'no-cors'`, with a 6 s timeout. Results are React state only. Nothing is stored and nothing runs when the tab is closed. Per `.claude/CLAUDE.md`, all health checks are client-side probes.
- The service list is `src/config/services.js`. Each entry may have `healthChecks.custom`. The `ping` and `dns` checks are per service in `useHealthCheck.js`.
- The server side already has a background collector. `agent/collector.py:Collector` runs three asyncio loops started by `agent/app.py`: host samples (15 s), container samples (30 s), and retention and rollups. It samples host metrics and containers, not HTTP services.
- Storage for the collector is SQL-Hub, through `agent/db.py`. The schema is in `agent/db.py` and is checked by `agent/tests/`.
- There is no alerting. The Navbar notifications bell is a stub ([157]).

## In scope (provisional, depends on Q1)
If Q1 is answered "server-side monitoring" (recommended below):
- A background probe loop in `pi-hub-agent` (`agent/collector.py`) that checks the HTTP services listed in the registry at a set interval and records each result (status, latency, time).
- Storage of the results in SQL-Hub through `agent/db.py`, with its retention handled by the existing prune and rollup task.
- A read route, `GET /api/services/status` and a history route, read tier, in the agent.
- The UI reads these results instead of probing from the browser. The browser probe stays as the fallback when the agent is unreachable.

## Out of scope
- Notifications and alerting, including the Navbar bell ([157]). Tracked separately if wanted.
- Widgets and the Phase 2 placeholder system ([155], [156]).
- Changes to how the services are registered (`src/config/services.js`).

## Acceptance criteria
<!-- Not written to DEV-Hub yet. Provisional, valid only for the server-side reading of Q1. -->
1. With no browser open, the agent records a status and latency for each registered HTTP service at the configured interval (test with a fake HTTP target).
2. A service that times out or refuses the connection is recorded as offline or timeout, and the loop keeps running (failure path test).
3. The status and history routes return the stored results, read tier, and refuse an unauthenticated call (test).
4. Stored probe rows are pruned on the existing retention schedule (test).
5. The UI shows the server results when the agent is reachable, and falls back to the browser probe when it is not (test for the fallback logic, no live service).
6. No test needs a live service. The live probe is an integration test, skipped by default.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Agent collector | `agent/collector.py` | New probe loop |
| Agent storage | `agent/db.py`, `agent/downsample.py` | New probe table, prune rule |
| Agent routes | `agent/routes_health.py` or a new `agent/routes_services.py` | Status and history routes |
| UI | `src/hooks/useHealthCheck.js`, `src/components/HealthPanel.jsx` | Read server results, fall back to the browser probe |
| Config | `src/config/services.js` | None (the probe list comes from the registry the UI already holds; see Q2) |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| The service registry | pi-hub (`src/config/services.js`) | available | The registry's `url` fields | The list of targets the agent probes | question (Q2): the agent must receive the list, and the registry lives in the browser |
| SQL-Hub storage | SQL-Hub | available | `agent/db.py` (existing) | Probe history | use |

## Constraints and fleet rules that apply
- Data goes to SQL-Hub, not a local file (`~/projects/CLAUDE.md`, SQL data source default).
- The agent is HTTP-only to other containers, with no shared Docker network.
- The agent's read and admin keys stay on the server (bug-928 Mode A). The UI reads through the console proxy.
- Tests run without live services. The probe test uses a local fake HTTP server.
- New and changed code has tests, including the failure path.

## Risks
- The agent probing many services adds load on the Pi and on each service. Mitigation: a fixed interval, with a concurrency limit.
- Two probes (server and browser) can disagree. Mitigation: the UI shows which one it is using.
- The probe list must be known to the agent. Mitigation: Q2 decides how it gets there.

## Questions
- Q1: what "real monitoring" means: server-side background probes (recommended), or only a fuller client-side check?
- Q2: how the agent learns which services to probe: a list kept in the agent's config (recommended), or pushed from the UI when it loads.
