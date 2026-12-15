---
artefact: scope
item: bug-157
ref: "[157] Adding a service/group with a duplicate label collides IDs"
project: pi-hub
version: 1
status: draft
supersedes: null
based_on: []
created: 2026-12-15T09:58:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [157] Adding a service/group with a duplicate label collides IDs

## Problem or goal
DEV-Hub says `handleAddService` (`src/App.jsx` 64-67) and `handleAddGroup` (78-81) derive new IDs from `slugify(label)` with no uniqueness check. Adding a second service labelled "AdGuard" would give id `adguard`, the same as the built-in service.

## Current state (as-is)
Checked against the code on `main` (commit dc050c9):

- `src/App.jsx` has no `handleAddService`, no `handleAddGroup` and no `slugify`. `grep -rn "handleAddService\|handleAddGroup\|slugify" src` returns nothing. The live app (`App.jsx` lines 1-90) renders `Shell`, `FleetConsole` and the logs and settings panels. It has no service or group editor.
- The only service editor is `src/components/ManageServices.jsx`. It is imported only by `src/components/Sidebar.jsx`, and nothing imports `Sidebar.jsx`. That is the legacy sidebar ([990] UI_MANIFEST section 6.2 describes the legacy Sidebar.jsx, not the live Shell sidebar).
- Where docs and code disagree, the code is trusted.

Conclusion: the add-service and add-group flows the bug describes are not in the live UI, so the collision cannot happen in the live app.

## In scope
None. No code change is needed for the described defect.

## Out of scope
- Removing the legacy `ManageServices.jsx`, `Sidebar.jsx` and `Dashboard.jsx` dead code. That is tracked under [992] Dashboard.jsx and HealthPanel.jsx are dead code that still hard-code a 6 s health timeout, and [990] UI_MANIFEST section 6.2.
- Adding a service or group editor to the live UI. That would be a new feature, and nothing in DEV-Hub asks for it.

## Acceptance criteria
Not written. Nothing is to be built. Closing the item is the user's decision (see the question).

## Affected areas
None.

## Dependencies
None.

## Constraints and fleet rules that apply
- DEV-Hub is the only tracker for bugs. Close, duplicate or keep open goes through DEV-Hub, not a local file.
- Cross-project scope: no change in another project is needed.

## Risks
- Closing the item as obsolete hides the defect if a service editor is added to the live UI later without a uniqueness check. Low risk, because no editor exists today. A future editor should carry its own test.

## Questions
- Q1: how to close [157] (see `questions.yaml`).

## Fast path
not eligible. There is nothing to build, so the nothing-to-build path applies (see dev-scope, "Nothing to build").
