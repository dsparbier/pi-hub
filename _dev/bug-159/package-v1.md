---
artefact: package
item: bug-159
ref: "[159] Health refresh interval/timeout/local-domain settings are stored but never applied"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["verify-v1.md"]
created: 2026-12-15T07:52:48Z
agent: claude-code
device: ubuntu-wsl
---

# Package: [159] Health refresh interval/timeout/local-domain settings are stored but never applied

## Version
- Previous: UI 1.9.2 (`ui-v1.9.2`)
- New: UI 1.9.3 (`ui-v1.9.3`)
- Component(s): ui
- Bump reason: patch. Bug fix: the saved refresh and timeout now apply, and the dead Local Domain field is removed. Agent (`api-v0.6.0`) unchanged.
- Files changed: `package.json`, `package-lock.json` (top-level and root package entries), `src/version.js`.

## Commit
- Message (four lines: version, changes, files, tests):
```
version: UI 1.9.3 (patch, bug fix; agent unchanged at 0.6.0)
changes: [159] Health refresh interval/timeout/local-domain settings are stored but never applied: the console uses the saved refresh (Off stops polling) and timeout; Local Domain removed from Settings
files: src/config/healthSettings.js (new), src/fleet/useFleetHealth.js, src/fleet/FleetConsole.jsx, src/App.jsx, src/components/Settings.jsx, src/hooks/useConfig.js, tests/health-settings.test.mjs (new), package.json, package-lock.json, src/version.js, docs/Project-Tracker.md, _dev/bug-159/
tests: npm test 37 passed, 0 failed (6 new in tests/health-settings.test.mjs); npm run build ok; check:keys ok; pytest-gate not applicable (JS repo); report _dev/bug-159/test-run.txt
```
- SHA: `ff57e6e`
- Tag(s): `ui-v1.9.3` (`3d6a0531a02abfc7d1188f1b53c6c5356c88c1b0` on origin; created by `/dev-push-tag`)
- Pushed: yes. `origin/main` = `ff57e6e`, checked by `git fetch` and `git ls-remote --tags origin ui-v1.9.3`.

## DEV-Hub release
- Release: 12, name `1.9.3`, version `1.9.3` (project 24, pi-hub)
- Item added: yes ([159] Health refresh interval/timeout/local-domain settings are stored but never applied)

## Rollback point
- `ui-v1.9.2`, the previous UI tag.
