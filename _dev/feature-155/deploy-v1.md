---
artefact: deploy
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 1
status: final            # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["package-v1.md"]
created: 2026-12-15T07:05:25Z
agent: claude-code
device: ubuntu-wsl
---

# Deploy: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## Target
- Service / host: pi-hub on pi-hub.local (`/opt/docker/pi-hub`), production
- Version deployed: UI 1.9.1 (tag `ui-v1.9.1`); agent 0.6.0 (unchanged)
- Commit before -> after: `48950de` -> `c320525` (34 commits pulled, including this item's `a0d0cb7`)

## Pre-checks
- Local: tree clean, on `main`, pushed; tag `ui-v1.9.1` exists. `TARGET` was `980f1fa`, then `c320525` after the "deploy held" commit, which is the commit deployed.
- Pi checkout: on `main`, clean, 0 ahead and 34 behind, so the pull was a fast-forward.
- Secrets (names only): `SQL_HUB_URL` and `SQL_HUB_DB_NAME` were missing from the Pi `.env`, so the deploy halted (Q3). Set on the Pi after your go-ahead (Q3 a):
  - `SQL_HUB_URL=http://sql-hub.pi-hub.local:1234` (the URL tool-hub uses on this Pi; the agent container resolves and reaches it with HTTP 200)
  - `SQL_HUB_DB_NAME=pi-hub-agent.db` (the `.env.example` default)
  - A backup of the previous `.env` is at `/home/dieter/pi-hub.env.bak-feature155` on the Pi, mode 600, outside the checkout.
- Migrations: none. The release changes UI code and the agent's storage target only; no schema change on the local database.
- Compose: `docker compose -f docker-compose.yml -f docker-compose.pi.yml up -d --build`.

## Result
- Status: succeeded
- Containers: `pi-hub` Up, `pi-hub-agent` healthy. Restart counts 0 and 0.
- Agent: log shows `pi-hub-agent 0.6.0 up`, and `connected to SQL-Hub at http://sql-hub.pi-hub.local:1234 (db=pi-hub-agent.db)`. No errors in the log tail.
- Health and version:
  - Console `http://127.0.0.1:31106/` returns 200.
  - Console path `/agent/health` returns 200.
  - Bundle served by the console contains `1.9.1`.
  - `/agent/api/services/status` returns 200 with server-side probe results (new in feature-145).
  - Agent host port `31107` is not published in this Pi's compose overlay, so the agent is checked through the console path. This is how it was already configured; the deploy did not change it.
- DEV-Hub deployment record: id 9 (production, 1.9.1, succeeded, release 10), linked to the item.

## Rollback
- Rollback point: `ui-v1.9.0` (commit before this item); the Pi's previous commit is `48950de`.
- Rollback command (run on the Pi): `cd /opt/docker/pi-hub && git checkout --detach 48950de && docker compose -f docker-compose.yml -f docker-compose.pi.yml up -d --build`. Restore the previous `.env` from `~/pi-hub.env.bak-feature155` only if the SQL-Hub keys must be removed.
- Used: no
