---
artefact: plan
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["scope-v2.md"]
created: 2026-12-15T06:29:35Z
agent: claude-code
device: ubuntu-wsl
---

# Plan: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## Stubs
No stubs: all dependencies available. The change is a deletion plus a static test, with no external dependency.

## Approach
Delete the unused placeholder component and its stylesheet, remove the manifest entry that describes it, and add one static guard test that fails if either the component name or the deleted files come back. The guard is a plain file scan run by `node --test`, so it needs no build and no running service.

Rejected alternatives (from the Q1 options, see scope-v2):
- Wire the placeholders into `WidgetPanel` and `WidgetEditor` as real Phase 2 widgets: needs a data design and its own scope.
- Keep the files and mark them parked: leaves dead code in the tree.

## Steps
| # | Step | Files / functions | Done when |
|---|---|---|---|
| 1 | Delete the placeholder component and stylesheet | `src/components/WidgetPlaceholder.jsx`, `src/components/WidgetPlaceholder.module.css` | Both files are gone and `git status` shows them deleted |
| 2 | Remove the manifest line for the placeholder | `docs/UI_MANIFEST.md` line 535 (`WidgetPlaceholder.jsx / .module.css  # Phase 2 placeholder`) | `grep -rn "WidgetPlaceholder\|PhaseBadge" docs src` returns nothing |
| 3 | Add the guard test. It exports a `findDeadPlaceholderRefs(rootDir)` helper and checks the real `src/` tree | `tests/no-dead-placeholder.test.mjs` (new), using `node:test`, `node:assert/strict`, `node:fs`, `node:path`, `node:os` | The file runs under `node --test tests/no-dead-placeholder.test.mjs` and all its tests pass |
| 4 | Confirm the suite and build | `package.json` `test` script (`node --test tests/*.test.mjs`), `npm run build` | `npm test` and `npm run build` both exit 0 |
| 5 | Version bump (Package stage): patch, UI only | `package.json` `version`, `package-lock.json` (top-level and `packages[""]` version), `src/version.js` | All three read the same new version |

Guard helper behaviour (step 3): walk `<rootDir>/src` recursively. For each file with extension `.js`, `.jsx`, `.mjs`, `.cjs`, `.ts`, `.tsx`, `.css` or `.html`, record a violation when its text contains `WidgetPlaceholder` or `PhaseBadge`. Record a violation for each of the two deleted paths (`src/components/WidgetPlaceholder.jsx`, `src/components/WidgetPlaceholder.module.css`) that exists under `rootDir`. Return the list of violations, empty when clean. The guard test file itself is outside `src/`, so its own mention of the names does not trip the scan.

## Test cases
| # | Test (file::name) | Covers step | Behaviour | Failure path |
|---|---|---|---|---|
| T1 | `tests/no-dead-placeholder.test.mjs::real src tree has no placeholder references` | 1, 2 | `findDeadPlaceholderRefs(repoRoot)` returns `[]` on the changed tree | This test is the failure path for the real tree: it fails if a reference is reintroduced |
| T2 | `...::flags a source file that imports WidgetPlaceholder` | 3 | Fixture `src/App.jsx` containing `import WidgetPlaceholder from './components/WidgetPlaceholder'` yields one violation naming `src/App.jsx` | Covered by this test (the detection itself) |
| T3 | `...::flags PhaseBadge in a stylesheet or markup file` | 3 | Fixture `src/x.css` containing `.PhaseBadge` yields one violation | Covered by this test |
| T4 | `...::flags the deleted files when they are restored` | 1, 3 | Fixture with `src/components/WidgetPlaceholder.jsx` present yields a violation for that path | Covered by this test |
| T5 | `...::passes a clean fixture` | 3 | Fixture with only an unrelated `src/App.jsx` yields `[]` | Negative control so T2 to T4 are not passing by accident |

Each fixture is created in a fresh directory under `os.tmpdir()` with `fs.mkdtempSync` and removed in an `after` hook. No network, no live service.

## Data, API and config changes
- None

## Versioning
- Bump: patch, component `ui`. Removing dead code with no user-visible change is a fix-level change. Current UI version is `1.9.0` (`package.json` line 3, `src/version.js`, `package-lock.json` lines 3 and 9). The new version is `1.9.1`.
- Files that carry the version: `package.json`, `package-lock.json` (both the top-level `version` and `packages[""].version`), `src/version.js`.
- Tag at Package: `ui-v1.9.1`. The tag is created only after the user confirms the push, through `/dev-push-tag`.
- No API change, so no `api-v` tag.

## Documentation to update (Document stage)
- `docs/UI_MANIFEST.md`: the line is removed in step 2, so Document only confirms it.
- `docs/Project-Tracker.md`: session log entry for the removal and the UI version bump.
- EA artefacts: skipped. No architecture deliverable changes (the register row says `Impact: None`).

## Estimate and priority
- Estimate: 1
- Priority: medium (unchanged from DEV-Hub)

## Risks and rollback
- Risk: a file outside `src/` (for example a doc or a test) mentions the names. Checked by the step 2 grep. The guard test only scans `src/`, so docs references would not fail it.
- Risk: a future Phase 2 work item needs the shimmer design. Recoverable from commit `c74842d`.
- Rollback: `git revert` of the Package commit restores the two files and the manifest line. The UI version is then bumped again with a new patch tag, never by moving `ui-v1.9.1`.
