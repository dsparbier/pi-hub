---
artefact: package
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["verify-v1.md"]
created: 2026-12-15T06:42:25Z
agent: claude-code
device: ubuntu-wsl
---

# Package: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## Version
- Previous: 1.9.0 (`ui-v1.9.0`)
- New: 1.9.1
- Component(s): ui
- Bump reason: patch. Dead code removed, no user-visible change. Agent unchanged at 0.6.0.

## Commit
- Message (four lines: version, changes, files, tests):
```
version: UI 1.9.0 -> 1.9.1 (patch); agent unchanged at 0.6.0
changes: remove the unused Phase 2 placeholder widgets (feature-155, Q1 option a). No importer existed; WidgetPanel is the live widget system. Adds a static guard that fails if WidgetPlaceholder or PhaseBadge reappear under src/. Also fixes the dev-cycle stub check, outside this repo, so it counts only the item's own markers (Q2 a).
files: src/components/WidgetPlaceholder.jsx (deleted), src/components/WidgetPlaceholder.module.css (deleted), tests/no-dead-placeholder.test.mjs (new), docs/UI_MANIFEST.md, docs/Project-Tracker.md, package.json, package-lock.json, src/version.js, _dev/feature-155/
tests: UI npm test 27 passed, 0 failed (5 new); npm run build passes; agent gate PASSED, 132 passed, 2 skipped, coverage 81% (agent/test-reports/pytest-0.6.0.txt, unchanged)
```
- SHA: (recorded after commit)
- Tag(s): ui-v1.9.1
- Pushed: pending `/dev-push-tag`

## DEV-Hub release
- Release: (id, name, version) set after the push
- Item added: no

## Rollback point
- `ui-v1.9.0` (the commit before this change). Restore with a new patch tag rather than moving `ui-v1.9.1`.
