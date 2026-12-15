# Pi-Hub Project Tracker

## Current Version
UI (`package.json`): 1.10.0 (`ui-v1.10.0`, built with [455] and [153]). Agent (`agent/__init__.py`): 0.6.2 (`api-v0.6.2`, start-up block [455]).

Deployed: pi-hub-agent 0.6.1 on pi-hub.local (commit da98f5f), 2026-12-15. DEV-Hub deployment 13, release 14. Live checks passed (see _dev/feature-145/validate-v1.md).

## Overview
Pi-Hub is a self-hosted front-end portal for a Raspberry Pi device (React 18 + Vite 5, CSS Modules, no UI library), served via a Docker multi-stage build (Nginx). As of 1.6.0 the compose project also runs a small FastAPI sidecar, `pi-hub-agent` (`agent/`), for native host metrics + a read-only container view — see [AGENT.md](./AGENT.md). See [UI_MANIFEST.md](./UI_MANIFEST.md) for the full design spec.

## Session Log

### 2026-12-15 — [244] Missing Installation, User and Developer guides: docs only
- Added `docs/Installation-Guide.md`, `docs/User-Guide.md` and `docs/Developer-Guide.md`, written from `docker-compose.yml`, `docker-compose.pi.yml`, `.env.example`, `package.json`, `.github/workflows/ci.yml`, `agent/config.py` and `agent/probe_targets.json`. No code change. Version: none (docs only).
- Not versioned documents, so no artefact-log row or snapshot tag. `docs/kh-publish.json` is not created, so the guides are not published to Knowledge-Hub at Close.

### 2026-12-15 — [455] Start-up info block on the console and agent: UI 1.10.0, agent 0.6.2
- `agent/startup.py` prints a `Pi-Hub start-up` block of six fields (FRONTEND_HOST/PORT/UI_VER, BACKEND_HOST/PORT/API_VER); missing values read `-`. The agent logs it in the lifespan (`agent/app.py`). The console's `nginx/11-startup-info.sh` prints the same block at container start (Dockerfile COPY).
- Values come from `docker-compose.yml` (both services) and `docker-compose.pi.yml` (hosts `pi-hub.local`). UI 1.9.6 → 1.10.0 in `package.json`, `package-lock.json`, `src/version.js`. Agent 0.6.1 → 0.6.2 in `agent/__init__.py`.
- Tests: `agent/tests/test_startup_info.py` (8 tests, offline; checks compose values equal the version files). Agent gate 0.6.2 passed.

### 2026-12-15 — [153] IP Ping card uses the server probe results first: UI 1.10.0
- `src/hooks/pingSource.js` gains `fleetPingFromServer`. `src/fleet/useFleetHealth.js` takes the agent's `/api/services/status` once per refresh and uses it for ping-only services (no `healthUrl`). Browser ping remains the fallback when the agent has no row, probing is off, or the payload is missing.
- Tests: `tests/fleetHealth-server.test.mjs` (6 tests). `npm test`: 55 pass, 0 fail. Lint: 0 errors, 1 pre-existing warning.

### 2026-12-15 — [154] No automated tests, lint config, or CI: UI 1.9.6
- Enhancement [154]. Full path (scope v2, plan v1 approved, build v1). Tests part closed (the `npm test` suite exists); the coverage gap is filed as [744] Add tests for drag-and-drop, localStorage persistence and health polling.
- Lint: ESLint 9 flat config (`eslint.config.js`) with `@eslint/js`, `globals`, `eslint-plugin-react-hooks` and `eslint-plugin-react`; `npm run lint` runs on `src`, `tests`, `scripts`. `rules-of-hooks` is an error, `exhaustive-deps` a warning. The React Compiler rules of hooks v7 (`refs`, `set-state-in-effect`) are off with a reason in the config. `src/fleet-ui/` is excluded: it is vendored from `_fleet/fleet_ui`, and fixes go upstream.
- Source fixes from the first lint run: unused variables removed, empty `catch` blocks given a reason comment, stale `eslint-disable` comments removed, `containers` memoised in `src/fleet/agent/Containers.jsx`, and `run` added to the effect dependencies in `src/fleet/useAgent.js`. One `exhaustive-deps` warning remains (caller-supplied `deps` spread), a warning and not a failure.
- CI: `.github/workflows/ci.yml` runs `npm ci`, `npm run lint`, `npm test` and `npm run build` on push and pull request to `main`. Node 20, no secrets.
- Tests: `tests/ci-and-lint-gate.test.mjs` (4 tests: config exports an array, lint script exists, workflow runs the four commands on push to main, no secrets referenced). `npm test` 49 passed, 0 failed; `npm run lint` exit 0; `npm run build` ok.
- Version line bumped: UI 1.9.5 → 1.9.6 (patch; tooling, no app behaviour change) in `package.json`, `package-lock.json` and `src/version.js`. Agent unchanged at 0.6.0.
- Not pushed yet. The first Actions run is checked after push (acceptance criterion 2).

### 2026-12-15 — [992] Dashboard.jsx and HealthPanel.jsx are dead code that still hard-code a 6 s health timeout: UI 1.9.5
- Bug [992]. Fast path (brief v1, build v1, verify v1). Removed the dead legacy dashboard: `src/components/Dashboard.jsx`, `Dashboard.module.css`, `HealthPanel.jsx`, `HealthPanel.module.css`, and `src/hooks/useHealthCheck.js`, which only Dashboard used. The hard-coded 6 s timeout went with them. `src/config/services.js` comment updated.
- Tests: `tests/no-dead-dashboard.test.mjs` (2 tests: the files are gone, and no source file imports them). `npm test` 45 passed, 0 failed; `npm run build` ok.
- Version line bumped: UI 1.9.4 → 1.9.5 (patch; dead-code removal) in `package.json`, `package-lock.json` and `src/version.js`. Agent unchanged at 0.6.0.
- Not deployed. Related dead code still in the tree (`ManageServices.jsx`, `Sidebar.jsx`, `ServiceCard`, `WidgetPanel`, `WidgetEditor`) is not covered by this change.

### 2026-12-15 — [991] No error boundary: any render error blanks the whole app: UI 1.9.4
- Bug [991] No error boundary: any render error blanks the whole app. Fast path (brief v1, build v1, verify v1). Added `src/fleet/ErrorBoundary.js` and wrapped the active view in `src/App.jsx`, keyed by view, so a render error shows a message with a retry button and the shell stays usable.
- Tests: `tests/error-boundary.test.mjs` (6 tests). The failure path for an error with no message was caught and fixed in the same change. `npm test` 43 passed, 0 failed; `npm run build` ok.
- Version line bumped: UI 1.9.3 → 1.9.4 (patch; bug fix) in `package.json`, `package-lock.json` and `src/version.js`. Agent unchanged at 0.6.0.
- Not deployed.

### 2026-12-15 — [159] Health refresh interval/timeout/local-domain settings are stored but never applied: UI 1.9.3
- Bug [159] Health refresh interval/timeout/local-domain settings are stored but never applied. Scope (fast path after Q1 a and Q2 a), brief v1, build v1, verify v1 and package v1 in `_dev/bug-159/`.
- The console now polls at the saved refresh interval (default 30 s, was a fixed 20 s) with the saved timeout (default 5 s, was a fixed 6 s). The refresh "Off" stops polling after the first check. The pure settings logic is in `src/config/healthSettings.js`.
- The Local Domain field is removed from Settings. Nothing read it.
- Tests: `tests/health-settings.test.mjs` (new), 6 tests. `npm test` 37/37 and `npm run build` pass.
- Not automated: the live polling interval and timeout on the console. Checked in the live Validate stage.
- Version line bumped: UI 1.9.2 → 1.9.3 (patch; bug fix) in `package.json`, `package-lock.json` and `src/version.js`. Agent unchanged at 0.6.0.
- Process note: the code was committed in the Build commit (`git` history shows it before Verify), not in Package as the cycle says. Its content is unchanged by this commit.

### 2026-12-15 — [103] Side-bar menu not displaying new categories categories: UI 1.9.2
- Bug [103] Side-bar menu not displaying new categories categories. Scope (fast path after Q1, answered a), brief v1, build v1, verify v1 and package v1 in `_dev/bug-103/`.
- The sidebar's "Jump to" group (the fleet categories) now shows on every view, not only the Fleet Console. A pick from Host Metrics or Containers opens the console and scrolls to that group. The list is built by `jumpGroups` in `src/config/sidebarGroups.js`.
- Tests: `tests/sidebar-jump.test.mjs` (new), 4 tests. `npm test` 31/31 and `npm run build` pass. The pytest gate does not apply to this JS repo; the project's own runner was used.
- Not automated: the rendered sidebar and the scroll after a view switch. These are checked in the live Validate stage.
- Version line bumped: UI 1.9.1 → 1.9.2 (patch; bug fix) in `package.json`, `package-lock.json` and `src/version.js`. Agent unchanged at 0.6.0.

### 2026-12-15 — EA baseline for pi-hub (docs only, no version bump)
- Added the EA baseline under `ea-repo/`, all at v0.1: the eight project-analysis documents (ERD, DEC, LDD, ACD, SED, SDD, NCD, SCD) and the 25 core TOGAF deliverables, each with its groups file where one applies. Source commit `2b6e781`.
- Logged all 33 versions in `ea-repo/archive/ea-artefacts-log.md`. Mermaid blocks parse. Knowledge-Hub publication and central view were updated by the publish step; five catalogues reported the central view as unchanged.
- Open items (decisions, not verified here): client-key retention, audit redaction, browser-config export, log-ingest timing, Pi hardware and OS. Listed in each document's findings.
- No application code, version line or tag changed.

### 2026-12-15 — [155] Entire 'Phase 2' widget placeholder system is built but completely unwired: UI 1.9.1
- Feature [155]. Q1 answered on the dashboard: option a, delete the unused placeholder. Scope v2, plan v1, build v1 and verify v1 in `_dev/feature-155/`.
- Removed `src/components/WidgetPlaceholder.jsx` and `WidgetPlaceholder.module.css`. Nothing imported them. Removed their line from `docs/UI_MANIFEST.md`.
- Added `tests/no-dead-placeholder.test.mjs`: a static scan that fails if `WidgetPlaceholder` or `PhaseBadge` reappear under `src/`, or if the deleted files come back. `npm test` 27/27 and `npm run build` pass.
- Version line bumped: UI 1.9.0 → 1.9.1 (patch; no user-visible change) in `package.json`, `package-lock.json` and `src/version.js`. Agent unchanged at 0.6.0.
- Dev-cycle tooling (outside this repo, `~/.claude/skills/dev-cycle`): the stub check now counts only the markers that belong to the item being verified (`split_owned_markers`). It had failed on [552]'s `STUB-1` marker. Regression tests in `~/.claude/skills/dev-cycle/tests/test_stub_scope.py`.
- Deployed 2026-12-15 to pi-hub.local (`/opt/docker/pi-hub`): `48950de` → `c320525`, which includes UI 1.9.1 (`a0d0cb7`). Live checks passed: console 200, bundle version 1.9.1, no restarts. DEV-Hub deployment 9, release 10 (released). The Pi `.env` gained `SQL_HUB_URL` and `SQL_HUB_DB_NAME`, so the agent stores its probe history in SQL-Hub.

### 2026-12-15 — [145] Backg ground monitoring for real monitoring: agent 0.6.0, UI 1.9.0
- Feature [145] Backg ground monitoring for real monitoring. Scope v2, plan v1 and build v1 in `_dev/feature-145/`.
- `pi-hub-agent` probes each registered HTTP service every `PROBE_INTERVAL_S` (default 60 s) with no browser open. Results go to the SQL-Hub table `service_probes`, kept `PROBE_RETENTION_DAYS` (default 14). Routes: `GET /api/services/status` and `GET /api/services/{id}/history`.
- The probe list `agent/probe_targets.json` is checked against `src/config/services.js` by a test, so it cannot drift silently.
- The UI's IP Ping card shows the server probe when the agent has one, and the browser probe otherwise, and says which.
- Version lines bumped: agent 0.5.0 → 0.6.0 (`agent/__init__.py`); UI 1.8.3 → 1.9.0 (`package.json`, `package-lock.json`, `src/version.js`). `src/version.js` had been 1.8.0, out of step with `package.json`.
- Stubs: none. The gate's deploy check will block a live deploy while feature-552's STUB-1 (debt [1]) is in the code; its approval must name STUB-1.

### 2026-12-15 — [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest: agent 0.5.0
- Feature [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest. Scope v2, plan v1, build v1 and verify v1 in `_dev/feature-552/`.
- `pi-hub-agent` now sends its WARNING-and-above records to the Pi-Hub log ingest (DR-0053), not to DEV-Hub. The token goes in the first frame, never in the URL (DR-0056). Every record carries `source: "pi-hub-agent"`.
- The ingest and token come from `PI_HUB_LOG_URL` and `PI_HUB_LOG_TOKEN`, set by hand per host. Streaming is off by default. The token is never stored in the DB, returned by the API, or shown by the container inspect route (which now blanks secret-named env values).
- Settings API takes `enabled` and `level` only; token and URL fields are 422. The level must be a real level name.
- The ingest is [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams, not yet built. Until it is live, leave streaming disabled.
- Version line: agent 0.4.0 → 0.5.0. Agent gate: 97 passed, 1 skipped (live-ingest test).
- Known gaps: no direct test for the config env read, or for a live restart on setting change; delivery is best effort (no retry queue). Recorded in `_dev/feature-552/verify-v1.md`.

### 2026-12-14 — [928] Console holds the keys server-side (Mode A): UI 1.8.3 / agent 0.3.4
- Bug [928] Pi-Hub console ships default agent keys in the browser bundle, scope v2 / plan v1 / build v1 / verify v1 in `_dev/bug-928/`.
- The console's nginx now holds the agent read and admin keys and the seven service keys (`/svc/<id>/api/admin/health|config`). It adds them to forwarded calls. The admin key is sent only on an allowlisted admin path (`agent/tests/test_nginx_admin_allowlist.py` keeps it in step with the routes).
- Start-up check `nginx/10-require-keys.sh` refuses to start on a missing key or upstream. It names the variable only.
- Agent WebSocket accepts the key from the `X-API-Key` header set by the console's nginx, and keeps the first-frame path. Tests: `agent/tests/test_ws_auth.py`. Agent suite 49 passed.
- Scanner `scripts/check-no-key.mjs` runs in the image build. Two `docs/` lines that quoted the old values were redacted. Git history still holds them; rotation is deferred (D7).
- Version lines: UI 1.8.2 → 1.8.3, agent 0.3.3 → 0.3.4.
- **[510] Pi-Hub agent client API key management (2026-12-15), agent 0.4.0 (`api-v0.4.0`, commit `ca60016`).** Managed client keys: create, list, revoke, delete and rotate under `/api/keys` (admin). Hash-only storage in `agent_client_keys`. Per-key token bucket (429 + `Retry-After`). Audit of key actions and denied use. Environment keys kept as break-glass. Admin allowlist in the console covers `/api/keys`. Tests: 75 passed, coverage 73%. Docs: `docs/AGENT.md` (*Managed client keys*), `docs/ACCESS-ALIGNMENT_v002.md` (A1 and A3 done; v001 superseded).

### 2026-10-27 — Release UI 1.8.2 / agent 0.3.3: DNS to Pi eth0, lock aligned
- UI patch bump 1.8.1 → 1.8.2; `package-lock.json` root aligned (was 1.6.0).
- Agent patch bump 0.3.2 → 0.3.3. Agent gate: 43 passed.
- Compose DNS moved to Pi eth0 (.75) with 8.8.8.8 fallback for both services.
- Pi redeployed; UI returns 200, agent healthy on 0.3.3.

### 2026-10-08 — Tracker cleanup

Removed the local bug, feature and enhancement tracker files (BUG-FIX-PLAN.md, Bugs-Tracker.md, Features-Tracker.md, dev-hub-sync.md). Those items are tracked only in DEV-Hub. Item references in the docs and memory were removed, and the session history stays. Version 0.3.1 (patch: documentation and comment-only changes).

### 2026-09-15 — [Rollout] Decision: pi-hub-agent gets Central Logs streaming only, not the full stack

Closes the fleet-wide logging audit's pi-hub task (`~/projects/_fleet/FLEET-LOGGING-STANDARD.md`
§5). **Decision, documented in `agent/dev_hub_stream.py`'s docstring**: pi-hub-agent does *not*
get the full in-app logging treatment (file logging + rotation + retention + a `View Logs`/
`Log Configuration`/`Log Streaming` viewer UI) the FastAPI hub apps get. Reasoning: it's a
low-volume sidecar (`logging.basicConfig` console-only today, captured fine by `docker logs`),
and this repo's own React frontend already ships a broader, more valuable capability for the
*fleet's* logs — `LogViewer.jsx`/`LogStream.jsx` stream host + every container's logs, a
superset of "one app's own file," not a mechanism this would compete with or need to duplicate.

What *is* worth the small added cost, and was built: mirroring the agent's own WARNING+ lines
into DEV-Hub's Central Logs (new `agent/dev_hub_stream.py`, ported from the fleet's asyncio
reference implementation, using `aiohttp` rather than `httpx` to avoid a second HTTP client
dependency — this repo already pins `aiohttp` for `sql_hub_client.py`), so an agent-side
problem is visible fleet-wide instead of requiring `docker logs pi-hub-agent` specifically.
New `GET /api/logs/streaming/status` (`routes_host.py`, same `require_read` auth as the rest of
that router). Enable is env-var-only (`DEV_HUB_LOG_STREAMING_ENABLED`/`DEV_HUB_URL`/
`DEV_HUB_API_KEY` — pi-hub-agent has no fleet_config integration to hang a live setting off).
Added `websockets` to `requirements.txt`.

**Not live-verified** — unlike every other rollout in this same audit, pi-hub wasn't part of
this session's locally-running fleet, so this is syntax-checked only (`ast.parse` clean), not
confirmed against a real DEV-Hub connection. Verify `GET /api/logs/streaming/status` reports
`connected:true` the next time pi-hub-agent is actually run with streaming enabled.

### 2026-08-29 (4) — `pi-hub-agent` metrics storage migrated to SQL-Hub
Closes the fleet-wide "default to SQL-Hub over a local/embedded DB" gap for this repo's one
backend (`~/projects/CLAUDE.md` "Application Fleet Architecture"; flagged as outstanding in
the 2026-08-29 (2)/(3) entries below, since Plan 1/2 had shipped with local SQLite).
- **Backend** (`agent/`): new `agent/sql_hub_client.py` — minimal async REST client for
  SQL-Hub's `/query/read` + `/query/write` (retries with backoff, idempotent
  `/databases/create` on connect). `agent/db.py` gained `SqlHubDatabase` (same public
  surface as the existing `Database`: `execute`/`query`/`query_one`/`scalar`/`get_meta`/
  `set_meta`/`ok`/`size_bytes`/`wal_checkpoint`/`incremental_vacuum`) and `open_database(cfg)`,
  which picks SQL-Hub whenever `SQL_HUB_URL` is set. `config.py` gained
  `sql_hub_url`/`sql_hub_api_key`/`sql_hub_db_name`; `app.py`/`deps.py` updated to call
  `open_database()` and type against `Database | SqlHubDatabase`. Zero changes needed in
  `collector.py`/`routes_*.py`/`tasks.py` — they only ever used `db.py`'s public surface.
  The local-sqlite `Database` class is unchanged and now serves as the test-only backend
  (`Database(":memory:")`, `tests/conftest.py`) — same pattern as fin-hub's
  `FLEET_TEST_SQLITE`. `wal_checkpoint()`/`incremental_vacuum()` are no-ops on the SQL-Hub
  backend (SQL-Hub owns that connection's lifecycle); `size_bytes()` is best-effort via
  `PRAGMA page_count`/`page_size` through `/query/read`, falling back to `0`.
- **Deployment**: `docker-compose.yml` sets `SQL_HUB_URL`/`SQL_HUB_API_KEY`/`SQL_HUB_DB_NAME`
  and drops the `./agent-data:/data` bind mount; gained
  `extra_hosts: host.docker.internal:host-gateway` (required on this engine — confirmed
  `host.docker.internal` does not resolve here without it). `.env.example` documents the
  three new keys (API key should be a dedicated one via SQL-Hub's
  `POST /admin/api-keys/create`, not its master key).
- **Docs**: `docs/AGENT.md` gained a "Data storage" section; its Deployment section's
  `agent-data/` chown step is replaced with the SQL-Hub key/env setup.
- **Verified**: all 43 agent tests pass unchanged; live end-to-end against a running
  SQL-Hub instance — rebuilt, healthy, real `host_samples`/`container_samples` rows
  confirmed landing in SQL-Hub via direct query.
- Tracked in DEV-Hub as a feature (`pi-hub-agent metrics storage migrated to SQL-Hub`,
  status `done`).

### 2026-08-29 (3) — Plan 2: native container management, retire Portainer (`docs/PLAN-container-management.md`)
- **Backend** (`agent/`): `docker_client.py` extended with control / image / exec calls
  (its lifecycle method renamed `start()` → `connect()` to free the name for the container
  action). New modules: `audit.py` (`AuditSpan` context manager + `redact_env` — Env stored
  as key names only), `tasks.py` (in-memory task registry, per-task frame buffer, WS replay
  on connect, TTL GC), `recreate.py` (`analyse` guards + `build_payload` from live inspect +
  `run_recreate` with rename-for-rollback), `routes_containers_ctl.py`, `routes_images.py`,
  `routes_tasks.py` (`WS /api/tasks/{id}`), `routes_exec.py` (`WS /api/containers/{id}/exec`,
  only mounted when `ENABLE_EXEC`; idle + max-duration timeouts, `MAX_EXEC_SESSIONS`,
  `EXEC_ALLOWED_CMDS`). `config.py` gained the exec knobs; `app.py` registers the Plan 2
  routers + a `TaskManager` on `app.state`. Tests: 41 total (17 new — recreate payload
  reconstruction from a captured inspect fixture, control-endpoint auth 401/403 + audit
  rows, admin task/exec WS first-frame auth, disallowed-cmd rejection, image list/df/prune).
- **Frontend** (`src/fleet/agent/`): `ExecTerminal.jsx` (`@xterm/xterm` + `@xterm/addon-fit`
  — **new deps**, `React.lazy` chunk so the base bundle is unchanged: xterm lands in a
  ~293 KB `ExecTerminal-*.js` that only loads on the Exec tab). `ImagePanel.jsx`,
  `AuditView.jsx`, `ActionButton.jsx`, `ConfirmDialog.jsx` (typed-name confirm for
  remove / recreate), `TaskProgress.jsx`. `Containers.jsx` now has Containers / Images /
  Audit tabs; `ContainerDetail.jsx` gained the action row + an Exec tab. `useAgent.js`
  extended with `useAdminActions` (`runAction` / `pullImage` / `pruneImages` /
  `pruneContainers`), `useTask`, `useExec`, `useImages`, `useAudit`, `useSystemDf`; the
  `wsConnect` return grew a `send()`.
- **Verified (unit + nginx)**: 43 agent tests pass; frontend build clean with the xterm
  code split out; through nginx — Plan 2 auth tiers (no-key 401 / read 403 / admin
  proceeds), image pull returns `202 {task_id}` and the task WS **replays buffered frames**
  to a late subscriber, task + exec WS reject the read key (4401), exec WS rejects a
  disallowed `cmd` (4403); `ENABLE_EXEC=false` removes only the exec route.
- **Verified (full end-to-end against a rootful daemon == the Pi model)**: built on the
  dev box's rootless daemon, `docker save | docker -c default load`, ran the stack on the
  rootful daemon (`group_add: [989]`, `uid 10001`) → `docker.ok:true`. Exercised
  list/inspect, logs (one-shot + follow), stats (one-shot + stream with rates),
  start/stop/restart/kill, images list/df, `image.pull` with **live layer progress** over
  the task WS, `containers/prune` + `images/prune`, **recreate** (happy path with
  rename-old-for-rollback; a forced-failure → rollback + `result:rolled_back` audit;
  compose-managed → **blocked without `force`**, proceeds with `force` + advisory
  warning), **exec** `/bin/sh` and `/bin/bash` (TTY, resize, exit code 3 propagated),
  `MAX_EXEC_SESSIONS=3` cap + slot drain, and a complete audit trail with `params`
  redacted (0 Env value leaks).
- **3 bugs found + fixed during E2E**: (1) `container.restart` — aiodocker's `restart()`
  takes `timeout=`, not `**kwargs` like `stop()`/`kill()` (was `TypeError`, now audited
  `ok`); (2) recreate payload — `inspect` is not a clean round-trip: a `Hostname` in the
  create body conflicts with `container:`/`host`/`none` network modes ("conflicting
  options: hostname and the network mode"), so `build_payload` now strips
  `Hostname`/`Domainname`/`MacAddress`/`ExposedPorts`/`PortBindings` for those modes;
  (3) `old_id` in the recreate result was the passed name, now the real container id.
  Also aligned the inspect endpoint's `recreate_warnings` to run the same
  `recreate.analyse()` the flow uses (was a misleading "not compose-managed" note).
- **Not done here** (plan §5): Portainer stays in `src/config/fleet.js` for the parallel
  run and is dropped at cutover once the Portainer parity checklist passes on the Pi;
  the `_retired/` move, the NPM route removal, and the DEV-Hub `/create-feature` are
  recorded in `.claude/memory.md`.
- Version bumped `1.6.0 → 1.7.0` (`package.json` + `src/version.js`).

### 2026-08-29 (2) — Plan 1: native monitoring, retire Beszel (`docs/PLAN-monitoring-consolidation.md`)
- **New backend service `pi-hub-agent`** (`agent/`, FastAPI + uvicorn on
  `python:3.12-slim-bookworm`; `aiodocker`, `psutil`, stdlib `sqlite3`). First backend in
  this repo. Modules: `app` (lifespan + routers), `auth` (two-tier `X-API-Key` +
  WebSocket first-frame handshake, close 4401), `config`, `db` (single-writer executor,
  WAL, full schema incl. `audit_log`), `host_metrics` (psutil + `/host` visibility
  handling, per-metric `source` tag), `container_metrics` (stats-frame math),
  `docker_client` (aiodocker wrapper + low-level Engine API), `collector` (15 s host /
  30 s container samplers + 30 min retention/rollup: 48 h raw + 90 d hourly AVG/MAX),
  `downsample`, `routes_host` / `routes_containers_ro` / `routes_health`. 24 pytest tests
  (`agent/tests/`, `requirements-dev.txt`).
- **Deployment wiring**: `docker-compose.yml` gains the `pi-hub-agent` service — no
  published port, `/var/run/docker.sock:ro` + `/:/host:ro` bind mounts (documented, the
  one deviation from HTTP-over-published-port), `group_add: [DOCKER_GID]`, `user 10001`,
  `read_only` + `cap_drop: ALL` + `no-new-privileges`, healthcheck. New
  `docker-compose.dev.yml` (loopback `31107:8080` for curl); `docker-compose.pi.yml` and
  `.gitignore` updated; `.env.example` added. `nginx.conf` gains `location /agent/`
  (variable upstream + Docker `resolver`, WS upgrade headers, `set` before
  `rewrite … break`). `docs/AGENT.md` created.
- **Frontend**: `src/App.jsx` now switches between three top-level views (`console` /
  `metrics` / `containers`) instead of scroll-anchor only — the metrics/containers views
  hold live WebSockets that must unmount when hidden. New: `src/fleet/useAgent.js`
  (agentFetch / wsConnect / polling hooks / stream helpers — `useFleetHealth.js`
  untouched), `src/fleet/extra-icons.jsx` (9 extra Lucide glyphs, merged over the base
  set), `src/fleet/agent/` (charts, gauges, HostMetrics, Containers, ContainerDetail,
  LogStream, StatsSparklines, `agent.module.css`). `src/config/fleet.js` gains the
  `AGENT` export + a `pi-hub-agent` infrastructure service; the `beszel` entry stays for
  the parallel run and is dropped at cutover (plan §8) once the parity checklist passes.
- **Verified**: agent unit tests pass; full stack (`docker compose … up`) builds; through
  nginx — `/agent/health` 200, host metrics current/range/info/collector-status all
  correct (temp degrades to `source:"unavailable"` on the WSL box, as designed), auth
  tiers 401/403, WebSocket auth handshake (4401 on bad key, streams on valid). Container
  endpoints could not be exercised end-to-end on the dev box (separate rootless daemon
  can't read the rootful `docker.sock`) — covered by unit tests with a fake Docker; will
  work on the Pi's single rootful daemon.
- **Not done here** (plan §9, recorded in `.claude/memory.md`): per-host `DOCKER_GID`,
  real API keys + browser `fleet.console.keys`, `chown 10001 agent-data` on deploy hosts,
  removing the `beszel.pi-hub.local` NPM route, the physical `_retired/` move of Beszel,
  and the DEV-Hub `/create-feature`. Beszel stays up until the parity checklist (plan §8)
  passes.
- Version bumped `1.5.11 → 1.6.0` (`package.json` + `src/version.js`) — first backend
  service, minor-worthy.

### 2026-08-08
- Fleet-wide docker-compose networking audit (`/align-docker-conf across all projects`, all ~12
  hub projects, not pi-hub-specific): this repo's own `docker-compose.yml` was already
  self-contained (single service, no cross-project network) — the only addition here was DNS/IPv4
  hardening: pinned `dns: [192.168.68.115, 192.168.68.57, 1.1.1.1]` (Pi-Hub's AdGuard/NGINX
  resolver, WiFi + eth0, then public fallback) and `sysctls: net.ipv6.conf.all.disable_ipv6=1`
  (IPv6 was causing local connectivity issues). Elsewhere in the same audit, removed the dangling
  `pi-hub-network` external network reference from sql-hub's compose file (nothing in this repo
  ever created it) and a similar `dev-hub_default` reference from invest-hub's. No app code
  changed here; `package.json`/`src/version.js` bumped to 1.5.10 (patch) to keep the version-sync
  convention this project already follows. Logged and resolved.

### 2026-07-16
  DEV-Hub bug/enhancement/feature for this project (15 bugs, 6 enhancements, 4 features), each
  with root cause, concrete fix approach grounded in current code, files touched, and a
  verification step, grouped into three phases (critical, functional correctness, hardening &
  cleanup) for a future Claude Code session to execute. Produced from a full-codebase audit; no
  app code changed and no DEV-Hub statuses touched — each item gets flipped to done via
  `/update-bug`/`/update-enhancement`/`/update-feature` as it's completed. No version bump
  (docs-only).

### 2026-07-12
- Migrated bug/feature/enhancement tracking to DEV-Hub per `docs/dev-hub-sync.md`. Created the
 `pi-hub` project in DEV-Hub (id 24), migrated the 3 resolved bugs from `Bugs-Tracker.md` and the 9 done features from `Features-Tracker.md`. No enhancements migrated — the "Next Planned Features" backlog
  was empty. `docs/Bugs-Tracker.md` and `docs/Features-Tracker.md` now carry a migration notice at
  the top; their original content is kept below as an archived snapshot. Evaluated
  `docs/READ-ME.dev-hub-logging.md` (Auto-Logging + "Report to DEV-Hub" menu) but skipped it per
  user decision — pi-hub is a pure static frontend (React/Vite, nginx-served, no backend process,
  settings in `localStorage`), so the doc's assumed Python backend/routers/log-watching don't have
  anywhere to attach without a larger architecture change; revisit if pi-hub ever grows a backend
  service. Version bumped to 1.5.9 (docs-only change, no app code touched).

### 2026-07-11 (2)
- Versioned the `.claude/commands/` slash-command definitions (`clean-project.md`, `commit-code.md`) that had been left untracked by the prior session — the user asked for these to be committed manually.

### 2026-07-11
- Ran `/clean-project`: reviewed folder structure (no drift found, nothing to move or purge), added `.vscode/` and `*.code-workspace` to `.gitignore` since those files hold personal Peacock/editor color settings rather than shared project config.
- Fixed a version-string desync: `package.json` had been left at `1.5.5` since the `v1.5.6` commit while `src/version.js` was bumped; both are now synced and bumped to `1.5.7`.
- Picked up an in-progress `docker-compose.yml` change (pending from before this session): container port mapping changed from `3030:80` to `0.0.0.0:31106:80` (and the commented-out dev override updated to match), binding explicitly to all interfaces on the new host port.
- Created `Project-Tracker.md`, `Features-Tracker.md`, and `Bugs-Tracker.md` (none existed previously) to track ongoing work going forward.

### Prior history (reconstructed from git log, pre-dates this tracker)
- `v1.5.6` — Fixed configuration retention bug in `App.jsx`.
- `v1.5.5` — Version bump.
- `d4e8fdd` — Service-specific links with tabbed console view.
- `v1.5.0` — Chore version bump.
- `dc14dd0` — Dashboard modernization: compact cards and widget management.
- `v1.0.0` — Stable release.
- Port changed from 3000 to 3030 (chore).
- `v0.1.0` — Initial versioned bump.
- UI/UX manifest added for AI-agent replication.
- Sidebar drag-and-drop reordering, fixed reorder-after-drop bug.
- Service detail simplified to health panel only.
- Console fills viewport; health panel spans full grid width.
- Group management in Edit Layout, extra URLs, "Open in Browser".
- Dynamic sidebar groups, Pi-Hub logger, service health panels (initial feature set).
