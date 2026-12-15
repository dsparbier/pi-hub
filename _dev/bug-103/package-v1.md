---
artefact: package
item: bug-103
ref: "[103] Side-bar menu not displaying new categories categories"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["verify-v1.md"]
created: 2026-12-15T07:40:06Z
agent: claude-code
device: ubuntu-wsl
---

# Package: [103] Side-bar menu not displaying new categories categories

## Version
- Previous: UI 1.9.1 (`ui-v1.9.1`)
- New: UI 1.9.2 (`ui-v1.9.2`)
- Component(s): ui
- Bump reason: patch. Bug fix, no new user-facing feature. Agent (`api-v0.6.0`) unchanged.
- Files changed: `package.json`, `package-lock.json` (top-level and root package entries), `src/version.js`.

## Commit
- Message (four lines: version, changes, files, tests):
```
version: UI 1.9.2 (patch, bug fix; agent unchanged at 0.6.0)
changes: [103] Side-bar menu not displaying new categories categories: the Jump-to fleet categories show on every view; a pick from Host Metrics or Containers opens the console and scrolls to the group
files: src/App.jsx, src/config/sidebarGroups.js (new), tests/sidebar-jump.test.mjs (new), package.json, package-lock.json, src/version.js, docs/Project-Tracker.md, _dev/bug-103/
tests: npm test 31 passed, 0 failed (includes 4 new in tests/sidebar-jump.test.mjs); npm run build ok; check:keys ok; pytest-gate not applicable (JS repo, no Python venv: gate reported venv drift, exit 3); report _dev/bug-103/test-run.txt
```
- SHA: recorded in the follow-up `_dev` commit (`git log --oneline` shows it on `main`)
- Tag(s): `ui-v1.9.2` (created by `/dev-push-tag`, after confirmation)
- Pushed: no (pending the push step in this session)

## DEV-Hub release
- Release: pending. Created or reused by the release step after the push.
- Item added: no (pending)

## Rollback point
- `ui-v1.9.1`, the previous UI tag (`ui-v1.9.1`).
