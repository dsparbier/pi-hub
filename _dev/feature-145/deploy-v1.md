---
artefact: deploy
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 1
status: draft
supersedes: null
based_on: ["package-v1.md"]
created: 2026-12-15T11:35:00Z
agent: claude-code
device: ubuntu-wsl
---

# Deploy: [145] Backg ground monitoring for real monitoring

## Target
- Service: pi-hub (console) and pi-hub-agent, host pi-hub.local (192.168.68.75).
- Version deployed: pi-hub-agent 0.6.1 (tag api-v0.6.1, commit eeb8c37). Console unchanged in this deploy (UI 1.9.6 per the main branch).
- Commit before: 56b50fa. Commit after: da98f5f (origin/main, includes the eeb8c37 fix and the dev-cycle records).

## Pre-checks
| Gate | Result |
|---|---|
| Local: clean and on main | PASS (after committing the item's deploy-stage record, da98f5f) |
| Local: pushed | PASS |
| Local: tag api-v0.6.1 exists | PASS |
| Pi: checkout on main, clean | PASS |
| Pi: fast-forward (22 commits behind, 0 ahead) | PASS |
| Secrets: every .env.example key set in .env (names only) | PASS, no missing keys. No values printed. |
| Migration | Additive: the new table service_probes is created at start. A git rollback leaves it empty and harmless. |
| Backup | Not taken: no existing data changes. |

## Result
- Deploy: `git pull --ff-only` to da98f5f, then `docker compose -f docker-compose.yml -f docker-compose.pi.yml up -d --build`. Both containers recreated.
- Containers: pi-hub-agent Up (healthy), pi-hub Up. Restart count 0 for both.
- Health: console `/` 200. Agent `/health` inside the container 200, version 0.6.1, db ok. Console proxy `/agent/health` 200.
- Version: agent reports 0.6.1, matching the tag.
- Feature check: `/agent/api/services/status` (through the console proxy) returns enabled true with 18 rows, statuses online and offline.
- Logs: a single SQL-Hub connection reset at startup, retried and connected. No traceback.
- Note: the agent is not published on a host port (no 31107); the health and version checks ran inside the container and through the console proxy.
- DEV-Hub: deployment recorded, production, succeeded, release 14.

## Rollback
- Rollback point: tag api-v0.6.0 (commit 626e777) on the agent; the Pi's previous commit is 56b50fa.
- Command on the Pi: `cd /opt/docker/pi-hub && git checkout --detach 56b50fa && docker compose -f docker-compose.yml -f docker-compose.pi.yml up -d --build`
- Used: no.
