---
artefact: verify
item: bug-103
ref: "[103] Side-bar menu not displaying new categories categories"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["build-v1.md"]
created: 2026-12-15T07:39:30Z
agent: claude-code
device: ubuntu-wsl
---

# Verify: [103] Side-bar menu not displaying new categories categories

## Test gate
- Command: `npm test` (`node --test tests/*.test.mjs`). The fleet `pytest-gate.sh` covers Python projects only. pi-hub is a JS project, so its own runner is used, as the stage allows.
- Mode: full. The whole JS suite is small (31 tests), and the change is in shared config and the App shell.
- Result: pass. 31 tests, 31 pass, 0 fail, 0 skipped. Also `npm run build` passes, and `npm run check:keys` passes.
- Report: `_dev/bug-103/test-run.txt`

## Planned test cases
| # | Test | Result |
|---|---|---|
| T1 | `tests/sidebar-jump.test.mjs::jumpGroups returns one item per fleet category, in FLEET_GROUPS order` | Pass |
| T1 failure path | `tests/sidebar-jump.test.mjs::jumpGroups with no usable input returns an empty item list and does not throw` | Pass |
| T2 | `tests/sidebar-jump.test.mjs::jumpGroups takes no view, so the list is the same on every view` | Pass |
| T3 | `tests/sidebar-jump.test.mjs::every service group id is a FLEET_GROUPS id, so no service is left without a category` | Pass |

## Acceptance criteria
| # | Criterion | Evidence |
|---|---|---|
| 1 | Host Metrics and Containers show the Jump-to group with the four categories | `jumpGroups` is called unconditionally in `src/App.jsx` (no view condition). Covered by T1. The rendered sidebar was not run in a browser here. See the residual check below. |
| 2 | Fleet Console Jump-to list unchanged | Same `jumpGroups(FLEET_GROUPS)` output as before on the console view (T1, T2). Code diff reviewed. |
| 3 | Pick from Host Metrics or Containers opens the console and scrolls to the group | Code path: `onSelect` sets `pendingScroll` and the view to console, and `useEffect` scrolls. Read in review. Not exercised in a browser. See the residual check below. |
| 4 | Category list from a pure function a test calls | `src/config/sidebarGroups.js::jumpGroups`, tested by T1, T1 failure path, T2. |
| 5 | `npm test` and `npm run build` pass | Both pass (see Test gate and the build log). |

**Residual check (not automated).** Criteria 1 and 3 depend on the rendered sidebar and on the scroll after a view switch. The repo has no DOM or browser test runner, and this environment has no browser to drive. They are checked in the live Validate stage, on the Host Metrics and Containers views, after deploy. Verify does not claim them as tested.

## Stub check
- Result: pass
- Stubs checked: none. The item has no stubs (`$DC stubs <dir> --phase verify`, exit 0).
- Problems: None. The check reports `STUB-1` at `agent/tests/test_dev_hub_stream.py:29` as another item's marker. It is not counted against this item.

## Code review
Review of the diff (`src/App.jsx`, `src/config/sidebarGroups.js`, `tests/sidebar-jump.test.mjs`) against the brief:
- The `useEffect` clears `pendingScroll` once it runs. If the group element is missing, it is still cleared, so a stale pick cannot scroll later. No issue.
- Hook order: the new `useState` and `useEffect` come before any return, and `App` has no early return. Safe.
- `jumpGroups` handles a missing list, so an empty fleet config renders an empty group, not an error. Covered by T1 failure path.
- Comments were changed from `bug-103` to the `[103] Name` form to follow the fleet rule. Done in this review.

Findings: none needing a code change. The one residual risk is the unrun browser check above.

## Outcome
- Result: pass, with the residual check (criteria 1 and 3) deferred to Validate.
- DEV-Hub test result is recorded below (environment: dev).
