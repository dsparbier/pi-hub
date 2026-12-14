---
artefact: package
item: bug-928
ref: "[928] Pi-Hub console ships default agent keys in the browser bundle"
project: pi-hub
version: 1
status: final
based_on: [verify-v1.md]
---

# Package: [928] Pi-Hub console ships default agent keys in the browser bundle

## Commit and tags
- Commit `bd5244b` on `main` (pushed; `origin/main` equals HEAD).
- Tags pushed: `ui-v1.8.3` (UI 1.8.2 → 1.8.3, rollback point `ui-v1.8.2`) and `api-v0.3.4` (agent 0.3.3 → 0.3.4, rollback point `api-v0.3.3`).
- Remote checks: `git ls-remote --tags origin` returns both tags.

## Gate
- PyTest gate (`~/.claude/scripts/pytest-gate.sh`, version 0.3.4): PASSED, full run (Dockerfile changed). Report `docs/test-reports/pytest-0.3.4.txt`; coverage 69%.
- Node tests `npm test`: 12 passed (run in Verify; not part of the PyTest gate).

## Documentation check
Manual rules 1–6 (no `scripts/docs_check.py` in this repo): no versioned document edited or added; no Mermaid block changed; tracker staged.

## DEV-Hub
- Release 1.8.3 (id 7, project 24) created; `[928] Pi-Hub console ships default agent keys in the browser bundle` added.
- The item stays at `testing` until Validate.

## Not in this commit
- `_dev/feature-510/state.json` (another item's cycle state; not part of this change).
- `_dev/bug-928/scope-v1.md` is a superseded draft and was not changed.
