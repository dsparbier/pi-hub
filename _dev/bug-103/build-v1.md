---
artefact: build
item: bug-103
ref: "[103] Side-bar menu not displaying new categories categories"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["brief-v1.md"]
created: 2026-12-15T07:39:00Z
agent: claude-code
device: ubuntu-wsl
---

# Build log: [103] Side-bar menu not displaying new categories categories

## Steps done
| Plan step | Commit-ready? | Files changed | Notes |
|---|---|---|---|
| 1. Pure function for the Jump-to group | Yes | `src/config/sidebarGroups.js` (new) | `jumpGroups(fleetGroups)` returns `{ label: 'Jump to', items }`, with items `grp-<id>` and labels. Empty or missing input gives no items. |
| 2. Show the group on every view, and handle picks from other views | Yes | `src/App.jsx` | The Jump-to group is always included. A `grp-` pick from Host Metrics or Containers sets the view to the console and stores the group in `pendingScroll`. A `useEffect` scrolls to it once the console is shown. Console behaviour is unchanged. |
| 3. Tests | Yes | `tests/sidebar-jump.test.mjs` (new) | Four tests: the item list and order, the same result on every call, the empty-input case, and the service-group check. |

## Tests written
| Test (file::name) | Brief test case | Result locally |
|---|---|---|
| `tests/sidebar-jump.test.mjs::jumpGroups returns one item per fleet category, in FLEET_GROUPS order` | T1 | Pass |
| `tests/sidebar-jump.test.mjs::jumpGroups takes no view, so the list is the same on every view` | T2 | Pass |
| `tests/sidebar-jump.test.mjs::jumpGroups with no usable input returns an empty item list and does not throw` | T1 failure path | Pass |
| `tests/sidebar-jump.test.mjs::every service group id is a FLEET_GROUPS id, so no service is left without a category` | T3 | Pass |

On the old code these tests cannot run: `src/config/sidebarGroups.js` did not exist, so the import fails. The App.jsx behaviour (the Jump-to group on non-console views, and the scroll after a switch) has no automated test yet. It is checked by `npm run build` and by the manual step in Verify.

Full suite: `npm test` gives 31 tests, 31 passing. `npm run build` succeeds.

## Stubs built
None. The brief has no stubs.

Check result: not applicable.

## Deviations from the plan
- The brief has no separate plan. Its acceptance criterion 3 (picking a category from another view scrolls to it) is implemented with a `pendingScroll` state and a `useEffect` in `src/App.jsx`. The brief did not spell out the mechanism.
- Test 2 in the brief ("view independence") checks that `jumpGroups` takes no view argument. It does not render the sidebar. Rendering checks need a DOM test runner, which the repo does not have. This is stated, not hidden.

## Findings outside this item
- None
