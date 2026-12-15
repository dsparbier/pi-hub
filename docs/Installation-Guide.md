# Pi-Hub — Installation Guide

Pi-Hub has two containers in one Compose project:

- **`pi-hub`**: the React console, built with Vite and served by Nginx on host port **31106**. Nginx also holds the agent and service keys and forwards `/agent/` to the backend.
- **`pi-hub-agent`**: the FastAPI backend (host metrics, container view and control, the service probes). It publishes **no** host port; it is reached only through the console at `/agent/`.

Sources: `docker-compose.yml` (base), `docker-compose.pi.yml` (live overlay), `.env.example` (agent settings), `Dockerfile`, `agent/Dockerfile`.

## 1. Prerequisites

- Docker Engine with the Compose v2 plugin (`docker compose version`).
- Node.js 20 and npm, only if you run the console outside Docker (`npm run dev`). The Docker build installs its own Node 20 image.
- Python 3 with `venv`, only if you run the agent tests outside Docker (see the Developer Guide).
- A `docker` group GID for the agent. Find it on the host with `getent group docker | cut -d: -f3`.
- SQL-Hub reachable from the agent, for metrics and probe history. Without `SQL_HUB_URL` the agent falls back to a local SQLite file.

## 2. Configure the agent

Copy the template and fill in every `<set>` value. `.env` is gitignored and must never be committed.

```bash
cp .env.example .env
```

Settings the agent reads (names only; see `.env.example` for the comments):

| Group | Names | Notes |
|---|---|---|
| Keys | `AGENT_READ_KEY`, `AGENT_ADMIN_KEY` | Two distinct strong random keys. The console Nginx adds them; the browser never sees them. |
| Console proxy keys | `SVC_<SERVICE>_KEY`, optional `SVC_<SERVICE>_UPSTREAM` | One per migrated backend. The upstream defaults to a host port via `host.docker.internal`. `SVC_AI_HUB_KEY` may be empty. |
| Docker | `DOCKER_GID` | Group id of `docker` on this host. |
| Metrics storage | `SQL_HUB_URL`, `SQL_HUB_API_KEY`, `SQL_HUB_DB_NAME` | Use a dedicated SQL-Hub key, not the master key. |
| Log streaming | `PI_HUB_LOG_URL`, `PI_HUB_LOG_TOKEN`, `PI_HUB_LOG_STREAMING_ENABLED` | Commented out. Streaming stays off until the Pi-Hub log ingest is live. |
| Service probes | `PROBE_ENABLED` (default `true`), `PROBE_INTERVAL_S` (60), `PROBE_TIMEOUT_S` (6), `PROBE_CONCURRENCY` (4), `PROBE_RETENTION_DAYS` (14) | Defaults are read in `agent/config.py`. |

Required names are marked `${NAME:?set in .env}` in `docker-compose.yml`, so `docker compose up` refuses to start when one is missing. The console's `10-require-keys.sh` also refuses to start when a required key is empty.

## 3. Install on the dev box

```bash
docker compose up -d --build
```

The console is then at `http://localhost:31106`. The agent is reached through it at `http://localhost:31106/agent/`.

For a live reload of the console without Docker, run `npm install` and then `npm run dev`. The dev server listens on port **3030**.

## 4. Install on Pi-Hub (live)

Pi-Hub runs the same base file with the live overlay:

```bash
cd /opt/docker/pi-hub
docker compose -f docker-compose.yml -f docker-compose.pi.yml up -d --build
```

The overlay sets `FRONTEND_HOST` and `BACKEND_HOST` to `pi-hub.local`. The host is reached at `pi-hub.local` (the SSH alias for `192.168.68.75`). The Pi-Hub deploy steps are in the `deploy-pi-hub` skill; this guide does not repeat them.

Do not run `docker compose config` on a host where you need to keep the values private: it prints the resolved environment, including keys.

## 5. Check the install

1. Containers are healthy: `docker ps --filter name=pi-hub` shows both `pi-hub` and `pi-hub-agent` as `healthy` or `Up`, with no restarts.
2. Start-up block: the agent logs a block that begins `Pi-Hub start-up` and lists six fields: Frontend Host, Frontend Port, Frontend UI Ver, Backend Host, Backend Port, Backend API Ver. A missing value reads `-`. Check it with `docker logs pi-hub-agent | grep -A7 "Pi-Hub start-up"`. The Nginx side prints the same block at container start: `docker logs pi-hub`.
3. Console: `http://<host>:31106` loads the dashboard.
4. Agent through the console: `http://<host>:31106/agent/health` returns the agent version. The agent's port is not published, so do not look for it on the host.
5. Probes: after one `PROBE_INTERVAL_S`, the IP Ping card in the console shows results for each service.

## 6. Updating

Pull the new commit, then run the same `up -d --build` command. A rebuild replaces both containers. Check the start-up block again after each update, because it shows the UI and API versions that are running.

## 7. Troubleshooting

- **Compose stops with "set in .env":** a required key is missing from `.env`. Add the name (see section 2).
- **The agent cannot read metrics or containers:** check `DOCKER_GID` against the host's `docker` group, and that the socket is mounted in `docker-compose.yml`.
- **`host.docker.internal` does not resolve:** the compose file adds `extra_hosts: host.docker.internal:host-gateway`. Keep it.
- **A service shows offline but is up:** probes use HEAD with `PROBE_TIMEOUT_S`. Raise the timeout only after checking that the service answers.
