---
artefact: scope
item: bug-155
ref: "[155] Unhandled JSON.parse crashes app on corrupted localStorage"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T07:43:47Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [155] Unhandled JSON.parse crashes app on corrupted localStorage

## Problem or goal
The DEV-Hub description says `src/App.jsx` (lines 27-42) calls `JSON.parse` on the raw `ph-services`, `ph-groups` and `ph-sidebar-open` values with no try/catch. A corrupted value would then throw during the first render, and with no error boundary the app would show a blank screen. The goal is to confirm whether this is still true and, if so, to fix it.

## Current state (as-is)
- The described code is no longer there. `src/App.jsx` was rebuilt on the fleet shell in commit `19d356c` and no longer reads `ph-services`, `ph-groups` or `ph-sidebar-open`. Grep of `src/` finds no reference to those keys. The key `ph-sidebar-open` is also gone; the shell uses its own key (`RAIL_KEY` in `src/fleet/Shell.jsx:23`).
- Every localStorage parse in the current code is guarded:
  - `src/hooks/useConfig.js:28` (`load`): try/catch, falls back to `DEFAULTS`.
  - `src/hooks/useWidgetConfig.js:10`: try/catch.
  - `src/fleet/useAgent.js:99`: try/catch around the WebSocket frame parse.
  - `src/fleet/agent/AuditView.jsx:15` (`fmtParams`): try/catch, returns the raw string.
- `grep -rln "ErrorBoundary\|componentDidCatch" src` returns nothing. The app has no error boundary, so a render error anywhere still gives a blank screen. This is the one part of the described failure that remains true, and it is not caused by localStorage.
- Docs and code agree that the sidebar keys are not in use. No doc names the removed keys as current.

## In scope
- Pending Q1. The scope depends on the answer. Nothing is changed until then.

## Out of scope
- The render-crash gap (no error boundary). If Q1 is answer a, it is filed as a new bug. If Q1 is answer b, it is built under this item.
- Migrating or clearing old `ph-*` keys.

## Acceptance criteria
<!-- Final criteria are written after Q1 is answered. -->
1. Pending Q1.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| None for answer a | | Close [155] with the evidence above; file the new bug. |
| Error boundary (answer b only) | `src/` (new boundary component, used at the app root) | Add a boundary with a recovery message, and a test. |

## Dependencies
None. The change is local to the UI.

| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| None | | | | | |

## Constraints and fleet rules that apply
- Fleet rule: bugs and features are tracked in DEV-Hub only. A new finding (the missing error boundary) is filed in DEV-Hub, not in a local file.
- Fleet rule: any code change needs an automated test (`npm test`). Answer b adds one.
- Reference items as `[id] Name`.

## Risks
- Closing [155] on the evidence above is wrong if a corrupt value can still crash the app through a path not found in this scan. Mitigation: the grep covered every `JSON.parse` in `src/` (four sites, all guarded).

## Questions
- Q1: what should happen to [155], given that the described code is gone (see `_dev/bug-155/questions.yaml`).

## Fast path
not eligible: an open question (Q1) is present. If Q1 is answer a, no code changes, and the item closes through the nothing-to-build path. If Q1 is answer b, the change is small and may be eligible for the fast path once Q1 is answered.
