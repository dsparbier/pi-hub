---
artefact: package
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 1
status: draft
supersedes: null
based_on: ["verify-v2.md"]
created: 2026-12-15T11:28:00Z
agent: claude-code
device: ubuntu-wsl
---

# Package: [145] Backg ground monitoring for real monitoring

## Version
- Agent: 0.6.0 -> 0.6.1 (patch). Files: `agent/__init__.py`, `docs/AGENT.md`, `docs/Project-Tracker.md`.
- UI: unchanged at 1.9.6.
- Reason: the history fix is a new patch on 0.6.0, which is already on origin/main.

## Commit
- Message: `pi-hub-agent 0.6.1: probe history returns the newest rows (feature-145)`, four lines (version, changes, files, tests).
- SHA: `eeb8c37`. Pushed to `origin/main`.
- Tag: `api-v0.6.1` (annotated), pushed.
- Commit gate: the agent gate passed at 0.6.1 (133 passed, 2 skipped), and `npm test` passed (49).

## DEV-Hub release
- Release 14, name `0.6.1`, version `0.6.1`, project pi-hub (24). Created in this run.
- Added: `[145] Backg ground monitoring for real monitoring` (feature-145).

## Rollback point
- Tag `api-v0.6.0` (the release before this fix; the 0.6.0 build at `9965481`).
