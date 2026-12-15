---
artefact: scope
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 2
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: scope-v1.md
based_on: ["scope-v1.md"]
created: 2026-12-15T06:29:02Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## Problem or goal
`src/components/WidgetPlaceholder.jsx` and its CSS implement shimmer widgets tagged "Phase 2", but nothing in the app imports them. They are dead code. Q1 was answered on the dashboard with option a: delete the placeholder files. This scope removes them, keeps the UI manifest accurate, and adds a guard so the dead code cannot be re-added unnoticed.

## Current state (as-is)
- `src/components/WidgetPlaceholder.jsx` (122 lines) exports `WidgetPlaceholder` (default) and `StatWidget`, `BarWidget`, `ChartWidget`, `GridWidget`, `ListWidget`. Each renders a `PhaseBadge` ("Phase 2"). Styles: `src/components/WidgetPlaceholder.module.css` (239 lines).
- A search of `src`, `tests` and `docs` finds no importer of `WidgetPlaceholder` or `PhaseBadge`. The only other mention is `docs/UI_MANIFEST.md:535` (the file tree line "Phase 2 placeholder").
- The live widget system is `src/components/WidgetPanel.jsx`, which switches on `widget.type` and imports only its own CSS module. `src/components/WidgetEditor.jsx` lists its four types. Neither uses the placeholder set.
- The files were added in commit `c74842d`. Git keeps them after removal.
- Tests run with `node --test tests/*.test.mjs` (`package.json` `test` script). Existing tests: `tests/check-no-key.test.mjs`, `tests/fleet-config.test.mjs`, `tests/nginx-template.test.mjs`, `tests/pingSource.test.mjs`.

## In scope
- Delete `src/components/WidgetPlaceholder.jsx` and `src/components/WidgetPlaceholder.module.css`.
- Remove the `WidgetPlaceholder.jsx / .module.css  # Phase 2 placeholder` line from `docs/UI_MANIFEST.md` (line 535).
- Add `tests/no-dead-placeholder.test.mjs`: scans `src/**` for `WidgetPlaceholder` or `PhaseBadge` and fails if either appears, and fails if the two deleted files exist.
- Version bump and `docs/Project-Tracker.md` entry happen in Package and Document, not here.

## Out of scope
- Wiring the placeholder widgets into the widget editor or dashboard (Q1 option b). Not chosen.
- Parking the files (Q1 option c). Not chosen.
- Any change to `WidgetPanel.jsx`, `WidgetEditor.jsx`, `useWidgetConfig.js` or widget behaviour.
- New widget types.

## Acceptance criteria
1. `src/components/WidgetPlaceholder.jsx` and `src/components/WidgetPlaceholder.module.css` are removed from the repository.
2. `tests/no-dead-placeholder.test.mjs` passes on the changed tree, and fails when a source file under `src/` contains `WidgetPlaceholder` or `PhaseBadge`, or when either deleted file is restored (the failure path is covered by a test that feeds a temporary fixture through the same check).
3. `npm test` and `npm run build` both pass.
4. `docs/UI_MANIFEST.md` no longer lists `WidgetPlaceholder`.
5. `WidgetPanel.jsx`, `WidgetEditor.jsx` and `useWidgetConfig.js` are unchanged in the commit.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Components | `src/components/WidgetPlaceholder.jsx`, `src/components/WidgetPlaceholder.module.css` | delete |
| Tests | `tests/no-dead-placeholder.test.mjs` (new) | add guard test (node test runner) |
| Docs | `docs/UI_MANIFEST.md` line 535 | remove the entry |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| None | | | | | |

## Constraints and fleet rules that apply
- UI versioning: the UI version is bumped in `package.json` and `src/version.js` together, in Package.
- Tests run without live services. The guard is a static file scan.
- Cross-project scope: changes stay in `~/projects/pi-hub`.
- DEV-Hub is the only tracker for bugs, features and enhancements.
- Commit only through `/commit-code` in Package.

## Risks
- Low. The removed code has no importer, so nothing at runtime changes. If a future Phase 2 needs the shimmer design, it is recoverable from `c74842d`.
- The guard test may need updating if a future feature legitimately uses the name `PhaseBadge`. The test message names the file to change.

## Questions
- None. Q1 answered on the dashboard: option a (delete).

## Fast path
not eligible: the item is a feature, not a bug or small enhancement, so the full path applies.
