---
artefact: scope
item: enhancement-424
ref: "[424] Decide pi-hub logging menu model: exception or page conversion"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T10:33:16Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [424] Decide pi-hub logging menu model: exception or page conversion

## Problem or goal
The fleet logging standard asks each app to lay out Logs as three fixed sub-items (View Logs, Log Configuration, Log Streaming). Pi-Hub's Logs is a modal viewer. The item asks for a decision: keep the modal as an exception, or convert Logs to a page.

## Current state (as-is)
- **Live menu.** `src/App.jsx:78` puts a footer item `logs` (label Logs) in the Shell. Its `onClick` sets `logsOpen`, and `src/App.jsx:87` renders `LogViewer` as a modal.
- **Fleet decision already recorded.** `~/projects/_fleet/FLEET-UI-DECISIONS.md` D13 (2026-10-18): option (a), keep the modal and record Pi-Hub as a documented exception. `~/projects/_fleet/FLEET-LOGGING-STANDARD.md:280` (§5) records the same exception.
- **Pi-Hub docs.** `docs/UI_MANIFEST.md` section 6.9 describes the LogViewer drawer. It does not mark Logs as an exception.
- **Code is not dead.** `src/main.jsx` renders `App`, so this path is live.

## In scope
- The decision for [424]: confirm D13 (a) or choose another option (Q1).
- Whether to add a docs note to `docs/UI_MANIFEST.md` section 6.9 (Q2).

## Out of scope
- Converting Logs to a page with the three sub-items. That needs the planned log features [547] View logs API and [548] Logs section first.
- Changes to `~/projects/_fleet` files. They belong to the fleet, not this project.

## Acceptance criteria
<!-- Written to DEV-Hub only after the answers (Q1, Q2). -->
1. The modal decision for pi-hub is recorded as D13 (a), or the user's alternative is recorded.
2. If Q2 is yes, `docs/UI_MANIFEST.md` section 6.9 states the exception and cites D13.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Docs (only if Q2 is yes) | `docs/UI_MANIFEST.md` section 6.9 | One short exception note. |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| Fleet decision D13 | `~/projects/_fleet/FLEET-UI-DECISIONS.md` | available | decision table row D13 | Basis of the exception | use |
| Log features [547], [548] | pi-hub (planned) | pending | not built | Needed only for option (b) | question (Q1 option b) |

## Constraints and fleet rules that apply
- Cross-project scope: the fleet files are read, not changed, from this session.
- Docs changes follow `~/.claude/docs-version-control.md` (Q2 only).

## Risks
- If the modal stays and no note is added, the next reader may think the layout was missed.

## Questions
- Q1: close [424] on D13 (a), convert, or keep open
- Q2: record the modal exception in `docs/UI_MANIFEST.md`

## Fast path
Not eligible until Q1 is answered. If Q1 is (a) and Q2 is no, the item is a nothing-to-build closure. If Q2 is yes, it is a docs-only brief.
