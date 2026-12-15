---
artefact: package
item: feature-552
ref: "[552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["verify-v1.md"]
created: 2026-12-15T04:34:24Z
agent: claude-code
device: ubuntu-wsl
---

# Package: [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest

## Version
- Component: api (pi-hub-agent). Previous 0.4.0, new 0.5.0. Minor bump: new behaviour and a changed config surface.
- UI: unchanged (1.8.3). No ui tag.
- Files carrying the version: `agent/__init__.py`.

## Commit
- Commit `55d1644`: "pi-hub-agent 0.5.0: stream WARNING+ logs to the Pi-Hub ingest (feature-552)".
- Gate: `agent` pytest gate passed, 97 passed, 1 skipped (live-ingest test).
- Pushed to `origin/main`. Verified: local HEAD equals origin/main.

## Tag
- `api-v0.5.0` on `55d1644`. Verified on the remote with `git ls-remote --tags origin api-v0.5.0`.
- Split tags: the tag registry now lists pi-hub as two components (api, ui), matching the split repo. Before this push it had one `v` component on `package.json`, which did not see the agent.

## DEV-Hub release
- Release 9, version 0.5.0 (project 24). [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest added to the release.

## Rollback point
- Rollback to `ca60016`, the agent 0.4.0 commit (managed client keys). No `api-v0.4.0` tag exists, so the commit is the rollback point.
