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
- Command: `$DC stubs _dev/feature-155 --phase verify`
- Result: **fail**. The item has no stubs of its own, and the check reports one problem:
  `STUB-1: marker at agent/tests/test_dev_hub_stream.py:29 has no stub in state.json`
- The marker belongs to feature-552 ([552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest). Its `_dev/feature-552/state.json` records STUB-1 as built, and `$DC stubs _dev/feature-552` passes.
- The cause is in the stub check, not in this change. `scan_markers()` scans the whole repository and `stub_report()` compares every marker with the state of the item being verified. It does not match a marker to the item that owns it.
- I did not add STUB-1 to this item's state, because that would claim a stub this item does not own.
- Problems: STUB-1 marker (see above). No problem in the changed files.

## Code review
- Reviewed by hand, not with `/code-review`. The change is a deletion, one doc line and one test file (about 90 lines).
- Checked: the guard test is under `tests/`, so its own mention of the names does not trip the `src/` scan. The fixture directories are removed after the run. The manifest tree still ends correctly after the LogViewer line.
- Findings: none.

## Outcome
- Held at Verify. The test gate and the JS checks pass. The stub check fails on another item's marker, so the cycle cannot pass Verify until that is decided. See the question on the dashboard.
- DEV-Hub: test result `pass` recorded (`pytest-gate`, env `dev`, report `agent/test-reports/pytest-0.6.0.txt`), and `tests/no-dead-placeholder.test.mjs` linked to the item.
