---
artefact: scope
item: bug-156
ref: "[156] Sidebar group collapse state is written to localStorage but never read back"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T09:17:20Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [156] Sidebar group collapse state is written to localStorage but never read back

## Problem or goal
DEV-Hub describes `ph-collapsed-groups` as dead data: written on every change in `src/App.jsx` (around line 47), never read back, so every sidebar group is collapsed on each page load. The description cites `src/App.jsx` lines 37-42 and 47.

## Current state (as-is)
Checked against the code on `main` (commit afa06a4):

- `src/App.jsx` no longer contains the cited code. Its groups come from `jumpGroups(FLEET_GROUPS)` (line ~45). There is no `ph-collapsed-groups` key and no `collapsedGroups` state.
- `grep -rn "ph-collapsed" src` returns nothing. The key is not written anywhere in the source.
- `src/components/Sidebar.jsx` is the legacy sidebar. It reads a `collapsedGroups` prop (line 38 and 129), but nothing imports it (see [990] UI_MANIFEST section 6.2, which says the same).
- The live shell is `src/fleet/Shell.jsx`. Its only persisted UI state is the rail mode under `RAIL_KEY` (line 23 and 32). It has no per-group collapse state.
- The docs (`ea-repo/PI-HUB_DEC_v0.1.md` and `.claude/CLAUDE.md`) mention `ph-collapsed-groups` only as a historical key name. Where the docs and the code disagree, the code is trusted.

Conclusion: the described defect is not present in the live code. The live UI has no group collapse state to write or read.

## In scope
None. No code change is needed for the described defect.

## Out of scope
- Removing the legacy `src/components/Sidebar.jsx` and its `collapsedGroups` prop. That dead code is tracked under [990] UI_MANIFEST section 6.2 describes the legacy Sidebar.jsx, not the live Shell sidebar.
- Adding per-group collapse persistence to the live shell. That would be a new feature, not this bug, and nothing in DEV-Hub asks for it.

## Acceptance criteria
Not written. Nothing is to be built, so the acceptance criteria are not set. Closing the item is the user's decision (see the question).

## Affected areas
None.

## Dependencies
None.

## Constraints and fleet rules that apply
- Cross-project scope: no change in another project is needed.
- DEV-Hub is the only tracker for bugs. Close, duplicate or keep open goes through DEV-Hub, not a local file.

## Risks
- Closing the item as obsolete hides a real problem if a collapse feature is added later without a test. Low risk, since no collapse state exists today.

## Questions
- Q1: how to close [156] (see `questions.yaml`).

## Fast path
not eligible. There is nothing to build, so the nothing-to-build path applies (see dev-scope, "Nothing to build").
