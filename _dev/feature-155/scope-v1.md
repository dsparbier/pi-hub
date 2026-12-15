---
artefact: scope
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T06:22:52Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## Problem or goal
The DEV-Hub item says `src/components/WidgetPlaceholder.jsx` implements shimmer/skeleton widgets tagged "Phase 2", but nothing in the app reaches them, so they are dead code. The goal is to decide what happens to them. The answer to Q1 sets the scope. Until Q1 is answered this scope only records the facts and the options.

## Current state (as-is)
- `src/components/WidgetPlaceholder.jsx` (122 lines) exports a default `WidgetPlaceholder` and five widgets: `StatWidget`, `BarWidget`, `ChartWidget`, `GridWidget`, `ListWidget`. Each one renders a `PhaseBadge` ("Phase 2"). Styles are in `WidgetPlaceholder.module.css` (239 lines).
- Repo-wide search (`src`, `tests`, `docs`) finds no importer of `WidgetPlaceholder` or `PhaseBadge`. The only other mention is `docs/UI_MANIFEST.md:535`, which lists the file as "Phase 2 placeholder".
- The live widget system is `src/components/WidgetPanel.jsx`, which switches on `widget.type` (`latency-chart`, `uptime-grid`, `stat-latency`, `status-badge`, per `WidgetEditor.jsx`). It imports only its own CSS module. It does not use the placeholder set.
- Widget state lives in `src/hooks/useWidgetConfig.js`, stored under `ph-widgets` in localStorage.
- The placeholder files were added in commit `c74842d` ("full service registry with categories and monitoring widget placeholders"). Git keeps them after any removal.

## In scope
- Carry out the answer to Q1 (see Questions). Under option A (recommended), that means:
  - delete `src/components/WidgetPlaceholder.jsx` and `src/components/WidgetPlaceholder.module.css`
  - remove the `WidgetPlaceholder` line from `docs/UI_MANIFEST.md` (line 535) and any surrounding reference that describes it as present
  - add a test that fails if any file under `src/` imports `WidgetPlaceholder` or `PhaseBadge`, so the dead code cannot come back unnoticed
- Note the removal in `docs/Project-Tracker.md` (done by the Package stage).

## Out of scope
- Wiring the placeholder widgets into the widget editor or the dashboard (option B). It needs a data design and its own scope.
- Changes to `WidgetPanel.jsx`, `WidgetEditor.jsx` or `useWidgetConfig.js`. Option A does not touch them.
- Widget behaviour and any new widget types.

## Acceptance criteria
<!-- Provisional: these apply under option A. Option B or C replaces them in scope-v2. -->
1. `src/components/WidgetPlaceholder.jsx` and `src/components/WidgetPlaceholder.module.css` do not exist in the repository after the change.
2. A test under `src/` (or `tests/`) fails when any source file imports `WidgetPlaceholder` or `PhaseBadge`, and passes on the current tree.
3. `npm run build` passes, and the `ph-widgets` widget behaviour in `WidgetPanel` and `WidgetEditor` is unchanged (existing tests still pass).
4. `docs/UI_MANIFEST.md` no longer lists `WidgetPlaceholder`.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Components | `src/components/WidgetPlaceholder.jsx`, `WidgetPlaceholder.module.css` | delete |
| Tests | new test under `tests/` (node test runner, as `tests/pingSource.test.mjs`) | add the import guard |
| Docs | `docs/UI_MANIFEST.md:535` | remove the entry |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| None | | | | | |

## Constraints and fleet rules that apply
- UI versioning: a UI change bumps the UI version in `package.json` and `src/version.js` together (both are checked in Package).
- Tests run without live services. The import guard is a static file scan.
- Cross-project scope: no changes outside `~/projects/pi-hub`.
- DEV-Hub is the only tracker for bugs and features.

## Risks
- Option A is hard to reverse only in the sense that the files must come back from git history. The history is intact, so the risk is low.
- If someone was about to wire these up, option A removes that starting point. Q1 is the decision that confirms it.

## Questions
- Q1: What should happen to the unwired Phase 2 placeholder widgets? (options a, b, c; a recommended)

## Fast path
not eligible: the item has an open question (Q1), and option B would change the widget system.
