---
artefact: deploy
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 1
status: final
based_on: [package-v1.md]
---

# Deploy: [510] Pi-Hub agent client API key management

- Gates: local clean, `main` pushed (`48950de`), tag `api-v0.4.0` pushed (`257ae441…`). Pi checkout `/opt/docker/pi-hub` on `main`, clean, fast-forward `87ffb94` to `48950de`.
- Migration: `agent_client_keys` is additive (`CREATE TABLE IF NOT EXISTS`) in the SQL-Hub database `pi-hub-agent.db`. No existing table or row changed. A rollback leaves an unused table. The user approved the deploy with `--deploy`.
- Compose: `docker compose -f docker-compose.yml -f docker-compose.pi.yml up -d --build`. Image rebuilt.
- Result: `pi-hub-agent` 0.4.0, healthy, restarts 0. Log: `db=sql-hub@…/pi-hub-agent.db`. `pi-hub` running, restarts 0.
- Rollback: `git checkout --detach 87ffb94` on the Pi, then the same compose command. Versions: agent 0.3.4 (`api-v0.3.4`).
- Secrets: no new keys. `.env.example` unchanged for this item. Names only checked.
