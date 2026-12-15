---
artefact: verify
item: enhancement-154
ref: "[154] No automated tests, lint config, or CI"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["build-v1.md"]
created: 2026-12-15T10:46:59Z
agent: claude-code
device: ubuntu-wsl
---

# Verify: [154] No automated tests, lint config, or CI

**Outcome: BLOCKED at the stub check (not passed).** The test gate passes. The stub check fails for a reason outside this change (see Stub check). Verify is not finished, and the stage is left open.

## Test gate
- Command: `npm test` (the project's own runner; `pytest-gate.sh` is for Python projects). Run mode: full, because the JS suite is small (49 tests) and the plan asks for every test.
- Result: 49 passed, 0 failed, 0 cancelled, 0 skipped. Environment: dev (WSL, Node 26.5.1, npm 11.17.0). Report: the npm output of this run (not committed).
- `npm run lint`: exit 0, 1 warning (`react-hooks/exhaustive-deps` on the caller-supplied `deps` spread in `src/fleet/useAgent.js`, a known, non-fatal warning recorded in the build log).
- `npm run build`: ok.

## Planned test cases
| Test | Result |
|---|---|
| eslint.config.js exists and exports a flat config array | pass |
| package.json defines a lint script that runs eslint | pass |
| ci.yml runs npm ci, lint, test and build on push to main | pass |
| ci.yml references no secrets | pass |
| Failure path: a commented-out lint step is reported missing | checked directly against the workflow text (MISSING: npm run lint); the active-step match fails as it should |
| Lint passes on the committed source | pass (exit 0) |

## Acceptance criteria
1. `npm run lint` exits 0 on the code: **evidence**, the lint run above (exit 0, 1 warning, not an error).
2. `.github/workflows/ci.yml` runs the four commands on push to `main`, and the first run after push passes: **not verified here**. The workflow content is checked by the gate test; the first Actions run needs a push, and push needs GitHub credentials this session does not have.
3. The tests part of [154] is closed, and [744] is filed for the coverage gap: **evidence**, DEV-Hub item [744] Add tests for drag-and-drop, localStorage persistence and health polling (created in Scope).

## Code review
Review run with `/code-review` (medium) over the working-tree diff. Findings and what was done:
- `src/App.jsx:87` still passed `services={[]}` to LogViewer, which no longer takes it. **Fixed** (prop removed).
- `.github/workflows/ci.yml` declared no `permissions:`. **Fixed** (`contents: read`).
- `tests/ci-and-lint-gate.test.mjs` matched workflow commands as substrings, so a commented-out step passed. **Fixed** (active-step match; failure path checked above).
- `src/fleet/useAgent.js`: the `admin` option is now unused, but six call sites still pass `admin: true` and the module header still documents it. **Not fixed here** (nit, behaviour unchanged). Filed for the next change to that file.
- `.claude/CLAUDE.md` Testing section says there is no test framework. **Not fixed here**: a documentation statement for the Document stage.
- `src/fleet/useAgent.js` `...deps` warning. **Noted**: the review's point is that a future caller could change the dependency size. The gate does not use `--max-warnings 0`, so the warning is not enforced. Left as is.
- Fleet test rule: the changed runtime functions (`agentFetch`, `wsConnect`, `usePoll`, Containers' memo) have no behaviour test. The changes are parameter removal and a stable dependency, with no behaviour change, so the new tests cover the gate, not the hook. **Open**: a hook test with a stubbed fetch would meet the rule more fully. Raised for the user to decide.
- `src/fleet/agent/HostMetrics.jsx:47` has an `eslint-disable-next-line react-hooks/exhaustive-deps` that this change did not touch (pre-existing). **Noted** for a later item.

## Stub check (blocks Verify)
`$DC stubs <dir>` exits 1 with: `STUB-1: marker at agent/tests/test_dev_hub_stream.py:29 has no stub in state.json`.
- This is the stub of [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest, in the agent project. This change does not touch `agent/`.
- The checker scans every STUB marker in the project, with no filter for the item. Decision DR-0073 (dev-cycle: "stub check counts only the item's own STUB markers") says it should count only the item's own markers. The check in `~/.claude/skills/dev-cycle/scripts/devcycle.py` (`stub_report`) does not do that.
- The helper is in the fleet skills folder, outside this repository. The cross-project rule stops this session from changing it. The stub check cannot pass for this item as the checker stands.
- Options, for the user: (1) fix the checker to scope markers to the item (DR-0073), then re-run Verify; or (2) accept a documented waiver for this item only. No waiver is recorded here.

## Outcome
- Test gate: pass. DEV-Hub test result recorded (`npm-test`, env dev). Test file linked to the item.
- Stub check: fail, due to the checker (see above). Verify is not finished.
- Next: Package and Deploy are not started. The code is not committed.
