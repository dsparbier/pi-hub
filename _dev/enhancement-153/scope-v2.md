---
artefact: scope
item: enhancement-153
ref: "[153] Health checks use mode:'no-cors', so they can't distinguish reachable from actually healthy"
project: pi-hub
version: 2
status: final
supersedes: scope-v1.md
based_on: []
created: 2026-12-15T11:10:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [153] Health checks use mode:'no-cors', so they can't distinguish reachable from actually healthy

Version 2 records Q1 b: keep [153] open and fix it through [145] server-side probes.

## Decision
The 12 ping-only services stay on the `no-cors` ping until [145] Background monitoring for real monitoring provides server-side probes. Then the ping path is retired for those services, and the console reads their status from pi-hub-agent. [153] stays open and is linked to [145].

## In scope
- Nothing is built for [153] now. This version records the dependency and the decision.

## Out of scope
- Changes to `src/fleet/useFleetHealth.js` before [145] lands.
- Relabelling the 12 services (Q1 option a, not chosen).
- Adding `/health` endpoints to other projects' services.

## Acceptance criteria
<!-- Written to DEV-Hub now. Verified when [145] lands. -->
1. The 12 services that have only a pingUrl get their status from the server-side probes of [145], not from a no-cors ping.
2. A service that returns HTTP 500 is shown as down by the console.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Console health display | `src/fleet/useFleetHealth.js` | Changed when [145] lands (not now). |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| [145] Background monitoring for real monitoring | pi-hub (in progress) | pending | DR-0069 (server-side probes in pi-hub-agent) | Real status for the 12 ping-only services | question answered: wait |

## Constraints and fleet rules that apply
- Same-origin and key rules (`src/config/fleet.js` header, Mode A).
- Cross-project scope: other projects' `/health` endpoints are not changed from here.

## Risks
- Until [145] ships, the 12 services are reported with the opaque ping. The console does not say so.

## Questions
- Q1: answered b (wait for [145])

## Fast path
Not eligible. The item is held on [145].
