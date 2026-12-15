---
artefact: scope
item: enhancement-151
ref: "[151] No confirmation before destructive delete actions (services/groups)"
project: pi-hub
version: 1
status: draft
supersedes: null
based_on: []
created: 2026-12-15T10:55:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [151] No confirmation before destructive delete actions (services/groups)

## Problem or goal
The item says deleting a service or a group happens on one click, with no confirmation, and that deleting a group also moves its services to "ungrouped". A misclick loses configuration.

## Current state (as-is)
- `src/components/ManageServices.jsx`: `ServiceRow` `onDelete` (button at line 115) and the `onDelete={() => onDelete(service.id)}` wiring at line 74.
- `src/components/EditLayout.jsx`: `onDeleteGroup(g.id)` at line 138.
- `src/components/Sidebar.jsx`: opens both components through `onManageServices` and `onEditLayout` (lines 203, 207).
- **Not live.** `src/App.jsx` imports `src/fleet/Shell.jsx`, `FleetConsole.jsx`, the agent views, `LogViewer`, `Settings`, `useConfig`, `version`, `fleet.js`, `sidebarGroups.js`, `healthSettings.js` and `ErrorBoundary.js`. It does not import `ManageServices`, `EditLayout` or `Sidebar`. The three files reference only each other and the stylesheet.
- The live console has no service or group delete action. The fleet registry is `src/config/fleet.js`, and a change to it is a code change, not a click.

## In scope
- The decision in Q1: close the item, or file a cleanup, or keep it open.

## Out of scope
- Adding a confirmation to the dead components (no live effect).
- Adding a live delete action (not requested).

## Acceptance criteria
<!-- Written to DEV-Hub only after Q1. -->
1. The item is closed, with the evidence that the delete actions are not reachable from the live app.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| This repository | none | No change in this run. |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| none | | | | | |

## Constraints and fleet rules that apply
- Dead-code handling: an earlier item removed dead components the same way ([992] Dashboard.jsx and HealthPanel.jsx, UI 1.9.5). The removal of dead code needs its own item, as in Q1 option b.

## Risks
- A later change that wires `ManageServices` back into the live app would expose the one-click delete. The item stays a reminder for that case (Q1 option c).

## Questions
- Q1: close as obsolete, close and file cleanup, or keep open

## Fast path
Not eligible: a question is open. It would be a nothing-to-build closure once Q1 is answered.
