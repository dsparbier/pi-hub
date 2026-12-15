---
artefact: verify
item: enhancement-154
ref: "[154] No automated tests, lint config, or CI"
project: pi-hub
version: 2
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: verify-v1.md
based_on: ["build-v1.md"]
created: 2026-12-15T10:51:28Z
agent: claude-code
device: ubuntu-wsl
---

# Verify: [154] No automated tests, lint config, or CI

Supersedes verify-v1.md. v1 stopped at the stub check. v2 records the fix and the decisions, and the final result.

**Outcome: PASS.**

## Decisions this run
- **Q1 (stub check): a.** The stub check was changed to count only this item's own STUB markers (DR-0073). The change is in the dev-cycle helper (`stub_report`, plus `own_markers` and `item_changed_files`). It counts a marker when its file is one this item changed (git diff against the base commit, and new files), or when its id is a stub in this item's state. Before the change, a marker of [552] in `agent/tests/test_dev_hub_stream.py` was counted against this item.
  - Check of the fix, with a probe: a malformed marker placed in a file this item changed was reported (no stub in state, missing fields, no guard). The probe file was removed afterwards.
  - The helper is fleet tooling outside this repository. The change is recorded here so it is visible; the dev-cycle owner should keep DR-0073 in the register.
- **Q2 (hook tests): a.** The gate tests are accepted for this release. The hook behaviour tests are filed as [745] Add behaviour tests for the agent hooks (agentFetch, usePoll, wsConnect) with a stubbed fetch, in the pi-hub project.

## Test gate
- `npm test`: 49 passed, 0 failed (45 existing, 4 gate tests). Environment: dev.
- `npm run lint`: exit 0, 1 warning (known, non-fatal).
- `npm run build`: ok.
- Stub check: `$DC stubs _dev/enhancement-154` exit 0 (no stubs in this item; no marker in its files).

## Planned test cases
| Test | Result |
|---|---|
| eslint.config.js exists and exports a flat config array | pass |
| package.json defines a lint script that runs eslint | pass |
| ci.yml runs npm ci, lint, test and build on push to main | pass |
| ci.yml references no secrets | pass |
| Failure path: a commented-out lint step is reported missing | checked directly: MISSING: npm run lint |
| Lint passes on the committed source | pass (exit 0) |

## Acceptance criteria
1. `npm run lint` exits 0: **evidence**, the lint run (exit 0, one warning).
2. The workflow runs the four commands on push to main, and the first run after push passes: the content is checked by the gate test. **The first Actions run is not yet seen**: it needs the push, which Package does. Recorded as the one criterion to confirm after the push.
3. The tests part of [154] is closed, [744] filed for the coverage gap, and [745] filed for the hook tests: **evidence**, the DEV-Hub items.

## Code review
Findings from the `/code-review` run in v1 were fixed (stale `services` prop, `permissions: contents: read`, active-step match in the gate test). Remaining nits are noted for Document or later items: the unused `admin` option in `src/fleet/useAgent.js` (six call sites), the `.claude/CLAUDE.md` Testing section (Document), and the pre-existing `eslint-disable` in `src/fleet/agent/HostMetrics.jsx:47`.

## Outcome
- Verify passes. The DEV-Hub test result (pass, `npm-test`, env dev) is recorded in v1 and stands. The test file is linked to the item.
- Package next: commit the code with the 1.9.6 version line, tag `ui-v1.9.6`, and push. The first Actions run is checked after the push.
