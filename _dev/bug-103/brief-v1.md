---
artefact: brief
item: bug-103
ref: "[103] Side-bar menu not displaying new categories categories"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T07:37:53Z
agent: claude-code
device: ubuntu-wsl
---

# Brief (fast path): [103] Side-bar menu not displaying new categories categories

## What and why
The sidebar's "Jump to" categories (Fleet backends, Frontends, Infrastructure, Tools & automation) are shown only on the Fleet Console view. On Host Metrics and Containers they disappear, so the new categories are not visible there. Q1 was answered (a): the categories are missing on those two views. The fix shows the same list on every view. On a non-console view, choosing a category opens the console and scrolls to that group, since the group anchors exist only on the console.

## Fast-path check
- [x] bug or small enhancement
- [x] a few files, one project
- [x] no schema, public API, architecture or dependency change
- [x] no `pending` or `unknown` dependency (Scope step 3a)
- [x] no open question for the user

## Acceptance criteria
1. On the Host Metrics and Containers views, the sidebar shows the "Jump to" group with the four fleet categories (Fleet backends, Frontends, Infrastructure, Tools & automation), in the order of `FLEET_GROUPS`.
2. On the Fleet Console view, the sidebar's "Jump to" list is unchanged.
3. Choosing a category from Host Metrics or Containers switches to the Fleet Console and scrolls to that group.
4. The category list is built by a pure function that a test can call, and the test covers the four categories, the view condition and the unknown-view case.
5. `npm test` passes, and `npm run build` passes.

## Changes
| # | File | Change |
|---|---|---|
| 1 | `src/config/sidebarGroups.js` (new) | Pure function `jumpGroups(fleetGroups)` returns the `Jump to` group object, with items `grp-<id>` and their labels. |
| 2 | `src/App.jsx` | Always include the "Jump to" group from `jumpGroups(FLEET_GROUPS)`. In `onSelect`, a `grp-` id from a non-console view sets the view to console and scrolls after render. |

## Tests
| # | Test (file::name) | Behaviour | Failure path |
|---|---|---|---|
| T1 | `tests/sidebar-jump.test.mjs::jumpGroups returns one item per fleet category` | Four items, ids `grp-backends`, `grp-frontends`, `grp-infrastructure`, `grp-tools`, labels from `FLEET_GROUPS`. | An empty or missing input returns no items (no throw). |
| T2 | `tests/sidebar-jump.test.mjs::jumpGroups is the same on every view` | The function takes no view argument, so the same result is returned for any call. | Passing an undefined group list returns an empty item list. |
| T3 | `tests/sidebar-jump.test.mjs::FLEET_GROUPS matches the group ids used by services` | Every service `group` in `src/config/fleet.js` is a `FLEET_GROUPS` id. | Fails if a service names an unknown group. |

No live services are used. The tests import `src/config/sidebarGroups.js` and `src/config/fleet.js` only.

## Estimate
1

## Documentation to update
- `docs/UI_MANIFEST.md`: the sidebar "Jump to" behaviour on the non-console views, if the manifest describes it.
