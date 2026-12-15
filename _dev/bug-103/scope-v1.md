---
artefact: scope
item: bug-103
ref: "[103] Side-bar menu not displaying new categories categories"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T07:35:47Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [103] Side-bar menu not displaying new categories categories

## Problem or goal
The DEV-Hub description of [103] is empty, so the exact symptom is not recorded. The title says the sidebar menu does not show new categories. Scope cannot tell from the code which view or which category the report means. Question Q1 asks the user.

## Current state (as-is)
- The sidebar that is rendered is `src/fleet/Shell.jsx`. It draws whatever `groups` it is given (`{ label, items }`).
- `src/App.jsx` builds those groups. "Monitor" always appears (Fleet Console, Host Metrics, Containers).
- A "Jump to" group is added only when `view === 'console'` (`src/App.jsx`). Its items come from `FLEET_GROUPS` in `src/config/fleet.js`: Fleet backends, Frontends, Infrastructure, Tools & automation.
- So on the Host Metrics and Containers views the Jump-to categories are not shown. This is deliberate in the code: the comment says scroll-anchor jumps only make sense on the console.
- The console page (`src/fleet/FleetConsole.jsx:64`) renders a section for every `FLEET_GROUPS` entry.
- Every `group:` value used in `src/config/fleet.js` (backends, frontends, infrastructure, tools) matches a `FLEET_GROUPS` id. So no service is left without a category.
- `src/config/groups.js` is the older four-group list (Infrastructure, Monitoring, AI & Agents, Data & Tools). It is not used by the Shell sidebar.
- Where docs and code disagree: none found for this area.

## In scope
- Only the category that the user identifies in Q1. Nothing is changed until Q1 is answered.

## Out of scope
- Redesigning the sidebar or the category list.
- The old `src/config/groups.js` list, unless Q1 shows it is the source of the symptom.

## Acceptance criteria
<!-- Final criteria are written after Q1 is answered. -->
1. Pending Q1.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Sidebar groups | `src/App.jsx` (groups, Jump-to condition) | Possibly: show the category list on every view (option a). |
| Fleet categories | `src/config/fleet.js` (`FLEET_GROUPS`, service `group`) | Possibly: fix an id or entry (option b). |
| Sidebar renderer | `src/fleet/Shell.jsx` | None expected. |

## Dependencies
None. The change is local to the UI and config. No service, API or data store is needed.

| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| None | | | | | |

## Constraints and fleet rules that apply
- UI change in the pi-hub frontend. Version bump on release (`package.json` and `src/version.js` must match).
- No backend change. No data store change.
- Tests: the repo has no test runner (`.claude/CLAUDE.md`, Testing). A test runner must be set up as part of this release, or the release is blocked (fleet rule: tests before release).

## Risks
- The wrong symptom is fixed if Q1 is answered incorrectly. Low cost: the item is re-scoped.
- Adding a test runner to a repo without one is a larger change than the bug itself. Plan to decide how small it can be.

## Questions
- Q1: which category is missing, and on which view (see `_dev/bug-103/questions.yaml`).

## Fast path
not eligible: an open question (Q1) is present. The fast path is ruled out until Q1 is answered; the item may become eligible after that.
