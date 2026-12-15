---
artefact: scope
item: enhancement-153
ref: "[153] Health checks use mode:'no-cors', so they can't distinguish reachable from actually healthy"
project: pi-hub
version: 3
status: draft
supersedes: scope-v2.md
based_on: ["scope-v2.md"]
created: 2026-12-15T12:10:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope v3: [153] Health checks use mode:'no-cors', so they can't distinguish reachable from actually healthy

Scope v2 held this item until [145] server-side probes were built. [145] is deployed (agent 0.6.1, 2026-12-15), so the hold is lifted and this version sets the build.

## Decision
- A service that the agent probes reads its status from `GET /agent/api/services/status` (the server probe). Status 5xx shows as down, as the server probe rule already does.
- The no-cors ping stays only as the fallback for a service with no server row, or when probing is off (`enabled: false`).
- This reuses `pickPingSource` in `src/hooks/pingSource.js`, which already implements the choice for the IP Ping card.

## In scope
- `src/fleet/useFleetHealth.js`: fetch the server status once per refresh; for each service with a row, use the server result; otherwise run the existing no-cors ping.
- Tests: the selection (server row wins, 5xx is down, no row or probing off falls back), and the fetch failure path (falls back, does not throw).

## Out of scope
- Changing `agent/probe_targets.json` or the probe rule (done in [145]).
- The browser probe in HealthPanel (already server-first since [145]).

## Acceptance criteria (carried from DEV-Hub, now checkable)
1. The services that had only a `pingUrl` get their status from the server probe when the agent has a row, not from a no-cors ping.
2. A service that returns HTTP 500 is shown as down.

## Path and estimate
- Fast path: a small UI change in one project, no schema, API, architecture or dependency change, no open question.
- Estimate: 1.

## Open questions
None.
