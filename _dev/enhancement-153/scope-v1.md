---
artefact: scope
item: enhancement-153
ref: "[153] Health checks use mode:'no-cors', so they can't distinguish reachable from actually healthy"
project: pi-hub
version: 1
status: awaiting-approval
supersedes: null
based_on: []
created: 2026-12-15T11:05:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [153] Health checks use mode:'no-cors', so they can't distinguish reachable from actually healthy

## Problem or goal
A health check that uses `mode: 'no-cors'` gets an opaque response for any HTTP status, so a service that returns 500 is reported up. The item asks for checks that tell reachable from healthy.

## Current state (as-is)
- `src/fleet/useFleetHealth.js:29` `pingNoCors` does `fetch(url, { method: 'HEAD', mode: 'no-cors' })` and reports `ok: true` whenever the request completes.
- `src/fleet/useFleetHealth.js:12` `fetchJSON` reads `res.ok` for services with `healthUrl`. These are correct checks.
- `src/config/fleet.js`: 11 services have `healthUrl`. 12 frontends have only `pingUrl` (for example `fin-hub-web`, `invest-hub-web`, `knowledge-hub-web`, `excalibur-web`, `adguard`, `npm`, `portainer`, `beszel`, `open-webui`, `n8n`, `jarvis-ui`).
- `src/fleet/FleetConsole.jsx` shows the result. It does not state what was checked.
- The browser cannot read the status of a cross-origin response that has no CORS headers. The `no-cors` mode is the only option for these hosts.

## In scope
- The decision in Q1: how the 12 ping-only services are reported.

## Out of scope
- Adding `/health` endpoints to the other projects' services (cross-project; they would be items in those projects).
- Changes to the pi-hub-agent probe code, which belongs to [145].

## Acceptance criteria
<!-- Written to DEV-Hub after Q1. -->
1. The reporting of the 12 ping-only services matches what is checked, as decided in Q1.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Console health display | `src/fleet/FleetConsole.jsx`, `src/fleet/useFleetHealth.js` | Depends on Q1. |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| Server-side service probes [145] | pi-hub-agent (this repo) | pending (in progress) | DR-0069 | Real status for ping-only services | question (Q1 option b) |

## Constraints and fleet rules that apply
- Same-origin and key rules: the browser calls same-origin paths only (`src/config/fleet.js` header, Mode A).
- Cross-project scope: other projects' `/health` endpoints are not changed from here.

## Risks
- Relabelling (option a) changes what the console shows for 12 services.
- Waiting for [145] (option b) keeps the opaque check until that item ships.

## Questions
- Q1: how the 12 ping-only services are reported

## Fast path
Not eligible: a question is open and the change depends on [145] or a UI decision.
