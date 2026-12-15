---
artefact: document
item: feature-552
ref: "[552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["package-v1.md"]
created: 2026-12-15T04:34:59Z
agent: claude-code
device: ubuntu-wsl
---

# Document: [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest

## DEV-Hub item
Note added on the item (2026-12-15): built in v0.5.0 (55d1644), tagged `api-v0.5.0`, release 9. Acceptance criteria 1 to 7 are met by tests, except that the live-ingest half of criterion 1 is an integration test that stays skipped until [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams is live.

## Documentation updated (as-is state)
| Document | Change | Committed in |
|---|---|---|
| `docs/AGENT.md` | New section "Central log streaming": target, first frame, source tag, off by default, rejected token, settings API, secrets in inspect output, best-effort delivery | 55d1644 |
| `docs/Project-Tracker.md` | Current version (agent 0.5.0), session log entry | 55d1644 |
| `.env.example`, `docker-compose.yml` | `PI_HUB_LOG_URL`, `PI_HUB_LOG_TOKEN`, `PI_HUB_LOG_STREAMING_ENABLED` | 55d1644 |
| Project memory | `project_log_streaming.md` (new) and its index line | not in repo (user memory) |

Other guides: the README and `.claude/CLAUDE.md` do not describe the log stream, so no change. `.claude/CLAUDE.md` still says the frontend is "pure static" and that is out of date from before 0.5.0. It is not this change's doing, and I did not rewrite it.

## API documentation
API touched: yes. The `PUT /dev-hub-stream/settings` body changed (token and URL fields refused, level validated), `GET /dev-hub-stream/status` gained fields, and `GET /api/containers/{id}` now blanks secret-named env values.
- `docs/openapi.json`: not present in this repo, and neither is `docs/kh-publish.json`. So there is no committed OpenAPI document to check or regenerate. Build did not miss a regeneration. Standing up the published API document is a project decision, filed as [565] Publish the pi-hub-agent OpenAPI document and guides to Knowledge-Hub.
- The hand-written API description is `docs/AGENT.md` (the updated section above).

## EA artefacts
None impacted. No `ea-repo/` in this project, and the change adds no architecture beyond DR-0053 and DR-0056. The ingest is the fleet's central log service, decided and recorded already.

## Decisions recorded
- DR-0066: build the agent client now; token from env only; streaming off until [544] is live (Q1 and Q3). Dashboard: not on it, answered in chat.
- DR-0067: browser console logs out of this item; agent only (Q2). Dashboard item for Q2 is marked actioned.
- DR-0068: plan v1 approved.
- Dashboard refresh: run at this stop (see the report).

## Technical debt and other findings filed
- [1] Replace the fake Pi-Hub ingest in the streaming tests with the real [544] endpoint (technical-debt, project 24). Blocked by [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams.
- [565] Publish the pi-hub-agent OpenAPI document and guides to Knowledge-Hub (feature, project 24). Raised by this Document stage.
- [2] "x" (technical-debt, project 24): created by mistake during Build, closed with a note. Needs deleting, by the user.
- Not filed, in the verify findings: a direct test for the config env read; a test for the live restart when settings change; a retry queue (delivery is best effort, by decision). These are recorded in `_dev/feature-552/verify-v1.md`.

## Docs commit
The docs were committed with the code in `55d1644`. There is no separate docs-only commit and no versioned document was added, so no snapshot tag applies. The docs check (rules of `docs-version-control.md` section 2) passed for that commit: no versioned documents, no Mermaid changes, staged index checked.
