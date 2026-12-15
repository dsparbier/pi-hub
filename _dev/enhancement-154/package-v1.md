---
artefact: package
item: enhancement-154
ref: "[154] No automated tests, lint config, or CI"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["verify-v2.md"]
created: 2026-12-15T10:51:45Z
agent: claude-code
device: ubuntu-wsl
---

# Package: [154] No automated tests, lint config, or CI

## Version
- Previous: UI 1.9.5 (`ui-v1.9.5`)
- New: UI 1.9.6 (`ui-v1.9.6`)
- Component(s): ui
- Bump reason: patch. Tooling only (lint config, CI workflow, tests of the wiring, lint-driven source tidy-ups). No change to app behaviour. Agent unchanged at 0.6.0.
- Files carrying the version: `package.json`, `package-lock.json` (root), `src/version.js`.

## Commit
- Message (four lines: version, changes, files, tests):
```
version: UI 1.9.6 (patch, tooling; agent unchanged at 0.6.0)
changes: [154] No automated tests, lint config, or CI. ESLint 9 flat config (npm run lint) and a GitHub Actions CI workflow (lint, test, build on push and pull request to main; read-only permissions; no secrets). Lint-driven tidy-ups in source (unused vars, commented empty catches, memoised containers, hook deps). Tests guard the lint and CI wiring.
files: package.json, package-lock.json, src/version.js, eslint.config.js, .github/workflows/ci.yml, tests/ci-and-lint-gate.test.mjs, src/App.jsx, src/components/LogViewer.jsx, src/components/ServiceCard.jsx, src/components/Sidebar.jsx, src/components/WidgetPanel.jsx, src/fleet/Shell.jsx, src/fleet/ThemeSwitch.jsx, src/fleet/agent/Containers.jsx, src/fleet/agent/ExecTerminal.jsx, src/fleet/useAgent.js, _dev/enhancement-154/
tests: npm test passed 49, failed 0 (4 new in tests/ci-and-lint-gate.test.mjs); npm run lint exit 0 (0 errors, 1 warning); npm run build ok; devcycle stubs ok; pytest-gate not applicable (JS repo, no Python change)

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>
```
- SHA: d6982a1
- Tag(s): ui-v1.9.6
- Pushed: yes (`origin/main` d974fdb..d6982a1; tag `ui-v1.9.6` new on origin)

## DEV-Hub release
- Release: 13, "1.9.6", version 1.9.6 (project 24, pi-hub)
- Item added: yes ([154] No automated tests, lint config, or CI)

## Rollback point
- ui-v1.9.5 (previous UI tag). Rollback is a revert of the 1.9.6 commit, or a deploy of ui-v1.9.5.
