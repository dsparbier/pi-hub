---
artefact: document
item: enhancement-154
ref: "[154] No automated tests, lint config, or CI"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["package-v1.md"]
created: 2026-12-15T10:53:25Z
agent: claude-code
device: ubuntu-wsl
---

# Document: [154] No automated tests, lint config, or CI

## DEV-Hub item
- Notes added: 2026-12-15 note on [154] "built in UI 1.9.6 (d6982a1, tag ui-v1.9.6)": ESLint config, CI workflow, guard tests. The note says acceptance criteria 1-3 are met. Criterion 2 (the first GitHub Actions run) is not confirmed until that run is checked; a correcting note is to follow once it is.
- Acceptance criteria met: 1 (npm run lint and npm test run locally and pass: lint 0 errors, test 49 of 49), 3 (tests guard the lint and CI wiring). Criterion 2 (first CI run green on GitHub) is pending, see above.
- Release: 1.9.6 (release 13), item added in Package.

## Documentation updated (as-is state)
| Document | Change |
|---|---|
| `.claude/CLAUDE.md` (Testing section) | Replaced "no test framework is configured" with the real state: `npm test` (node:test), `npm run lint` (ESLint 9 flat config), the CI workflow and what it runs. Old text was wrong after this change. |
| `docs/Project-Tracker.md` | Already carries the UI 1.9.6 entry and version line (committed in d974fdb and cb0362b). No change in this stage. |

## API documentation
<!-- API touched: yes or no. If yes: the openapi_export.py --check result for docs/openapi.json, and the API documentation file updated. -->
- API touched: no

## EA artefacts
<!-- One row per EA document version written in this stage (with --no-publish). Close publishes every row. "None impacted" with the reason, or "no ea-repo" with the question id. -->
- None impacted. The change adds tooling only (lint config, CI workflow, guard tests). No schema, interface, module structure, deployment, network or scope change, so none of the ea-*-create triggers in the Document table apply.

## Decisions recorded
<!-- Each decision made in the cycle with its Decision Register id (DR-nnnn); then the /decision-dashboard refresh result. -->
- DR-0079: [154] scope answers Q1-Q3 (a, a, a) and plan approval (ESLint 9 and CI in scope; lint in CI).
- DR-0073 (already recorded): verify Q1, stub check counts only the item's own markers.
- Verify Q2 (hook behaviour tests filed as [745]) is not a separate register entry. It is covered by the item's filed-finding note below.
- Earlier cycle decisions recorded in this session, same register: DR-0080 [151] closed obsolete; DR-0081 [424] closed on D13 option a; DR-0082 [239] closed, tunnel serves n8n only, follow-up [743] in the n8n project; DR-0083 [153] held on [145] (proposed). Their register `ref` fields carry shortened titles; the full DEV-Hub titles are in each decision text.
- Dashboard: NOT refreshed in this stage. The `/decision-dashboard` run did not complete in this session (see the run report). The cycle's questions are not yet on the Decisions board. Needs a normal `/decision-dashboard` run for pi-hub.

## Technical debt and other findings filed
<!-- As [id] Name. -->
- [744] Add tests for drag-and-drop, localStorage persistence and health polling (pi-hub, filed in Scope v2)
- [745] Add behaviour tests for the agent hooks (agentFetch, usePoll, wsConnect) with a stubbed fetch (pi-hub, filed in Verify)
- [743] Put Cloudflare Access in front of n8n (public via tunnel) (n8n project, filed from [239])

## Docs commit
- SHA: (recorded after the commit)
- Documentation check: no versioned documents changed (`.claude/CLAUDE.md` is not a versioned document), so no log row or snapshot. Diff reviewed: one file, docs-only, no version bump.
- Snapshot tag: none (no versioned documents added)
