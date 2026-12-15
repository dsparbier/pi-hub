---
artefact: build
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["plan-v1.md"]
created: 2026-12-15T06:35:36Z
agent: claude-code
device: ubuntu-wsl
---

# Build log: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## Steps done
| Plan step | Commit-ready? | Files changed | Notes |
|---|---|---|---|
| 1. Delete the placeholder component and stylesheet | yes | `src/components/WidgetPlaceholder.jsx` (deleted), `src/components/WidgetPlaceholder.module.css` (deleted) | Deleted in the working tree. Not staged, so Package stages them. |
| 2. Remove the manifest line | yes | `docs/UI_MANIFEST.md` (tree line 535 removed; the LogViewer line now ends the `components/` list) | `grep -rn "WidgetPlaceholder\|PhaseBadge" src docs` returns nothing. |
| 3. Add the guard test | yes | `tests/no-dead-placeholder.test.mjs` (new) | Exports `findDeadPlaceholderRefs(rootDir)`. Scans `src/` and checks the two deleted paths. |
| 4. Confirm the suite and build | yes | none | `npm test` passes; `npm run build` passes (see Tests). |
| 5. Version bump | not in Build | none | Done in Package (UI 1.9.0 to 1.9.1), as the plan says. |

## Tests written
| Test (file::name) | Plan test case | Result locally |
|---|---|---|
| `tests/no-dead-placeholder.test.mjs::real src tree has no placeholder references` | T1 | pass (after the deletions) |
| `tests/no-dead-placeholder.test.mjs::flags a source file that imports WidgetPlaceholder` | T2 | pass |
| `tests/no-dead-placeholder.test.mjs::flags PhaseBadge in a stylesheet` | T3 | pass |
| `tests/no-dead-placeholder.test.mjs::flags a deleted file when it is restored` | T4 | pass |
| `tests/no-dead-placeholder.test.mjs::passes a clean fixture` | T5 | pass |

Full run: `npm test` 27 of 27 pass (the 5 new tests are in the 27). `npm run build` exits 0.

T1 was not run against the pre-change tree, so its failure there is not recorded. T2 to T5 use fixtures, so they test the detection logic and do not depend on the tree state.

## Stubs built
None. The plan has no stubs.

Check result: not applicable (no stubs).

## Deviations from the plan
- None

## Findings outside this item
- None
