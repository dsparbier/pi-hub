---
artefact: verify
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["build-v1.md"]
created: 2026-12-15T06:37:06Z
agent: claude-code
device: ubuntu-wsl
---

# Verify: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## Test gate
- Command: `~/.claude/scripts/pytest-gate.sh /home/dieter/projects/pi-hub/agent 0.6.0`
- Mode: full. The gate chose a full run because `src/components/WidgetPlaceholder.jsx` was deleted, which the selection rules treat as a deleted file.
- Result: pass. 132 passed, 2 skipped, coverage 81%.
- Report: `agent/test-reports/pytest-0.6.0.txt`. The committed report was restored after the run, because the agent version does not change in this item.
- JS suite: `npm test` 27 passed, 0 failed (includes the 5 new tests in `tests/no-dead-placeholder.test.mjs`). `npm run build` exits 0.

## Planned test cases
| # | Test | Result |
|---|---|---|
| T1 | `tests/no-dead-placeholder.test.mjs::real src tree has no placeholder references` | pass |
| T2 | `...::flags a source file that imports WidgetPlaceholder` | pass |
| T3 | `...::flags PhaseBadge in a stylesheet` | pass |
| T4 | `...::flags a deleted file when it is restored` | pass |
| T5 | `...::passes a clean fixture` | pass |

## Acceptance criteria
| # | Criterion | Evidence |
|---|---|---|
| 1 | `WidgetPlaceholder.jsx` and `WidgetPlaceholder.module.css` are removed | `git status` shows both deleted; `ls src/components/WidgetPlaceholder*` finds nothing |
| 2 | Guard test passes on the tree, and fails on a violation or a restored file | T1 passes; T2 to T4 cover the violation and restore cases |
| 3 | `npm test` and `npm run build` pass | `npm test` 27/27; build exit 0 |
| 4 | `docs/UI_MANIFEST.md` no longer lists `WidgetPlaceholder` | `grep -rn "WidgetPlaceholder\|PhaseBadge" src docs` returns nothing |
| 5 | `WidgetPanel.jsx`, `WidgetEditor.jsx`, `useWidgetConfig.js` unchanged | `git diff HEAD --stat` lists none of them |

## Stub check
- First run: **fail**. `STUB-1: marker at agent/tests/test_dev_hub_stream.py:29 has no stub in state.json`. The marker belongs to [552] (feature-552 records STUB-1 as built).
- Cause: the dev-cycle stub check scanned the whole repository and compared every marker with the item's own state.
- Fix (Q2, option a, approved by the user): `split_owned_markers()` in `~/.claude/skills/dev-cycle/scripts/devcycle.py` counts only the markers that belong to this item (their id is one of the item's stubs, or their file is changed by this item). Other markers are listed under `other_item_markers` and are not checked. Regression tests: `~/.claude/skills/dev-cycle/tests/test_stub_scope.py` (5 tests, pass).
- Second run: **pass**. `$DC stubs _dev/feature-155 --phase verify` exits 0. Stubs checked: none (this item has no stubs). Other-item markers ignored: `STUB-1 at agent/tests/test_dev_hub_stream.py:29`.
- `$DC stubs _dev/feature-552` still passes after the fix.

## Code review
- Reviewed by hand, not with `/code-review`. The change is a deletion, one doc line and one test file (about 90 lines).
- Checked: the guard test is under `tests/`, so its own mention of the names does not trip the `src/` scan. The fixture directories are removed after the run. The manifest tree still ends correctly after the LogViewer line.
- Findings: none.

## Outcome
- Pass. The test gate, the JS checks, the acceptance criteria and the stub check all pass. The stub check was fixed in dev-cycle tooling under Q2 (option a).
- DEV-Hub: test result `pass` recorded (`pytest-gate`, env `dev`, report `agent/test-reports/pytest-0.6.0.txt`), and `tests/no-dead-placeholder.test.mjs` linked to the item.
