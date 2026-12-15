---
artefact: document
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 1
status: final
based_on: [package-v1.md]
---

# Document: [510] Pi-Hub agent client API key management

## Documents changed
| File | Change |
|---|---|
| `docs/AGENT.md` | Auth row updated; new section *Managed client keys* (routes, storage, tiers, rate limit, audit, WebSocket). |
| `docs/ACCESS-ALIGNMENT_v002.md` | New version. A1 and A3 done. Supersedes v001, which was committed and is kept unchanged. |
| `docs/Project-Tracker.md` | Current version (agent 0.4.0) and a session entry for [510]. |
| `.claude/memory.md` | A note on managed keys, the rate limit and the allowlist. |

Not changed: `docs/ACCESS-ALIGNMENT_v001.md` (committed and versioned; not edited, per docs-version-control). `.env.example` needs no change: managed keys are created through the API, not through `.env`.

## API documentation
The OpenAPI schema is not published separately in this repo (no `docs/openapi.json`). The routes are described in `docs/AGENT.md` and in each route's docstring.

## Technical debt to file (DEV-Hub)
- Rotation of the default environment keys (D7) is still open. Not part of [510].
- Rate-limit counters are per process. Two console containers would each allow the full rate. Single-container deployment today, so no action now.

## Decisions taken in this cycle
- The `agent_client_keys` table lives in the agent's own schema, so it works on SQLite and on the SQL-Hub backend (fleet SQL default). Recorded in the Decision Register by the decision-register hook when filed.

## Documentation commit
The docs go in the Close commit with the deploy record. This stage's file list is in the artefact.
