# pi-hub — Project Primer

Project-level context, scoped to this repo (`pi-hub`) only — not a global setting.

`pi-hub` is a self-hosted dashboard/portal that presents links, status, and health checks
for the other services in this personal fleet. The frontend is React 18 + Vite 5 with CSS
Modules, built as a static bundle and served by Nginx. Since 2026-08-29 it also has a backend
container, **`pi-hub-agent`** (FastAPI, in `agent/`). That backend provides host metrics,
container lifecycle control, image management and an exec terminal. It is reached through the
console's `/agent/` Nginx path and publishes only on `127.0.0.1:31107`. Per-user config
(services, groups, theme, sidebar state, refresh/timeout settings) still lives in the browser's
`localStorage` under `ph-*` keys.

For evolving decisions, gotchas, and pending cross-project amendments, see
`.claude/memory.md`, imported automatically below.

@.claude/memory.md

## Naming: this project vs. "Pi-Hub" the fleet

Two distinct things share the name, and it's worth keeping straight:

- **`pi-hub`** (this repo, `~/projects/pi-hub`) — the specific Node/Vite React app described
  above: a dashboard that *links to* other services.
- **"Pi-Hub"** — the informal name for the whole physical-host / distributed-service fleet
  this app is a dashboard *for*. Confirmed from a sibling doc, `sql-hub/docs/PI_HUB_README.md`:
  "**Pi-Hub** is a **distributed service platform** that provides a unified ecosystem for
  database management, automation, and operational tooling" spanning SQL-Hub, Tool-Hub,
  automation/scheduling, and an operations layer. That platform runs on a physical Raspberry
  Pi host reachable at `192.168.68.75` (eth0, primary since 2026-10-14) and `192.168.68.115`
  (WiFi), with services individually addressable as `<name>.pi-hub.local`. The old eth0
  address `192.168.68.57` is no longer in use.

This repo's own branding leans into the shared name — `index.html`'s `<title>` is "Pi-Hub",
and `useConfig.js`'s default `hubName` is `'Pi-Hub'` — so when reading code/docs here, "Pi-Hub"
in a UI string or default config usually means the fleet-branding sense, while "pi-hub" as a
repo/package/directory name means this frontend specifically.

## Ecosystem context

This is one project among sibling "hub" apps under `~/projects/` (sql-hub, tool-hub, dev-hub,
ai-hub, fin-hub, invest-hub, knowledge-hub, excalibur, jarvis-ui, derek-ui, ai-hub.ollama), each
an independent git repo / Docker Compose project. Standing fleet rule: **every hub is
self-contained and HTTP-only** — no shared/external Docker networks between projects;
cross-service calls go over published host ports (`host.docker.internal` for same-host,
`*.pi-hub.local` static hostnames for the remote Pi host). This repo's `docker-compose.yml` is
already compliant: no `networks:` entry pointing at another project. The `pi-hub` service is
the static frontend served by Nginx; the `pi-hub-agent` service (`agent/`) is configured from its
container environment (`docker-compose.yml`), and it reaches the fleet only over HTTP.

`src/config/services.js` — the app's central service registry — is the clearest evidence of
this: every entry's `url` is a plain `http://` address to a fleet sibling, e.g. `sql-hub` at
`http://192.168.68.115:1234`, `tool-hub` at `http://tool-hub.pi-hub.local`, plus
infrastructure/monitoring/AI-agent services (AdGuard, NGINX proxy, Portainer, Uptime Kuma,
Netdata, Beszel, speedtest tools, Open WebUI, n8n, PocketBase, and AI agents jarvis/derek/lois/
pepper/alfred at `*.ai.local`). The browser reads these targets from its own registry. Health
checks have two paths. The browser probe (`src/hooks/useHealthCheck.js`) is a client-side `fetch()`
and is the fallback. Since feature-145 (in build), `pi-hub-agent` also probes each service on the
server, and the UI reads those results first. Browser keys are not used: the console Nginx holds
the agent and service keys (Mode A, bug-928).

DEV-Hub logging: the frontend has no backend process of its own, so the browser-side auto-logging
integration (`docs/READ-ME.dev-hub-logging.md`) stays skipped (evaluated 2026-07-12). The backend
is `pi-hub-agent`, which streams its own WARNING-and-above records to the Pi-Hub log ingest
(feature-552). Streaming stays off until the ingest [544] is live.

**Fleet-wide SQL default** (`~/projects/CLAUDE.md`'s "Application Fleet Architecture", added
2026-08-15): every hub should default SQL database sources to a SQL-Hub service over a local
DB. Here, `pi-hub-agent` stores its metrics and probe history in SQL-Hub when `SQL_HUB_URL` is set,
and only falls back to a local SQLite file when it is not. The frontend stores its settings in
browser `localStorage`, which is not a database.

## Tech stack

- **React** 18.3, **Vite** 5.4 (`@vitejs/plugin-react`), CSS Modules per-component
  (`*.module.css`) — no CSS/UI framework.
- No state management library — component state + `localStorage` persistence via small custom
  hooks (`useConfig`, `useTheme`, `useWidgetConfig`, `useHealthCheck`) and a `LoggerContext`.
- Build/serve: multi-stage `Dockerfile` — `node:20-alpine` builds (`npm ci && npm run build`),
  then `nginx:1.27-alpine` serves the static `dist/` output with a hand-written `nginx.conf`.

## Repo structure

```
src/
  App.jsx                 — top-level layout/state orchestration (services, groups, active view,
                             modals: ManageServices, EditLayout, LogViewer, Settings)
  main.jsx                — React root mount
  version.js               — app version string shown in the sidebar
  components/              — Navbar, Sidebar, Dashboard, ServiceCard, ServiceConsole,
                             ManageServices, EditLayout, LogViewer, Settings, WidgetPanel,
                             WidgetEditor, HealthPanel (+ .module.css each)
  config/
    services.js             — central service registry: id/label/icon/description/category/
                               group/status/url/links/healthChecks per fleet service
    groups.js                — sidebar groups: Infrastructure, Monitoring, AI & Agents, Data & Tools
  hooks/                    — useConfig, useHealthCheck, useTheme, useWidgetConfig
  context/LoggerContext.jsx — in-app log buffer (DEBUG/INFO/WARN/ERROR), feeds LogViewer
  styles/                   — index.css, themes.css (CSS custom properties, dark/light themes)
docs/                       — see "Docs map" below
Dockerfile, docker-compose.yml, nginx.conf, vite.config.js, index.html
```

State keys persisted to `localStorage`: `ph-services`, `ph-groups`, `ph-config`, `ph-theme`,
`ph-accent`, `ph-sidebar-open`, `ph-collapsed-groups`.

## Key config / ports

- **Dev server** (`vite.config.js`): port `3030`, `host: true` (listens on all interfaces).
- **Docker Compose** (`docker-compose.yml`): single `pi-hub` service, host port
  `31106` → container port `80` (nginx), bound to `0.0.0.0`. DNS pinned to
  `[192.168.68.115, 192.168.68.57, 1.1.1.1]` (Pi-Hub's AdGuard/NGINX resolver). **Stale as of
  2026-10-14:** the Pi's eth0 is now `192.168.68.75`, so this list should be checked against
  the live Pi before the next redeploy. IPv6 disabled
  (`sysctls: net.ipv6.conf.all.disable_ipv6=1`) — both added in a 2026-08-08 fleet-wide
  networking/DNS audit, no app code involved. A commented-out `pi-hub-dev` service in the same
  file documents (but does not itself provide — no `docker-compose.dev.yml` exists in this
  repo) an intended hot-reload override via
  `docker compose -f docker-compose.yml -f docker-compose.dev.yml up`.
- **Nginx** (`nginx.conf`): SPA fallback (`try_files … /index.html`), long-cache immutable
  headers for static assets, gzip on.

## How to run / develop

From `package.json` scripts:

```
npm run dev       # vite dev server, port 3030
npm run build     # vite build -> dist/
npm run preview   # vite preview of the production build
```

Production deployment is via Docker: `docker compose up -d --build` builds the multi-stage
image and serves it on host port 31106.

## Testing

- **Tests:** `npm test` runs `node --test tests/*.test.mjs` (Node's built-in test runner; no
  Jest/Vitest). The suite covers the app's logic and guards (error boundary, health settings,
  dead-code guard, CI and lint wiring). Tests must not call live services.
- **Lint:** `npm run lint` runs ESLint 9 with the flat config in `eslint.config.js`
  (`src`, `tests`, `scripts`). `src/fleet-ui/` is vendored and excluded.
- **CI:** `.github/workflows/ci.yml` runs `npm ci`, `npm run lint`, `npm test` and
  `npm run build` on push and pull request to `main`. Read-only permissions, no secrets.
- Run all three locally before a release. A release is not done if any of them fails.

## Known quirks

- **Version-string sync**: `package.json`'s `"version"` and `src/version.js`'s exported
  `version` constant are two independent strings that must be bumped together by hand: a prior
  session found and fixed a real drift between them (a past DEV-Hub bug, "stuck at 1.5.5 while
  the app reported 1.5.6"). At the time this file was written, `package.json` reports `1.5.10`
  while `src/version.js` reports `1.5.9` — worth checking (and syncing) before relying on either
  as ground truth for the current version.

## Docs map (`docs/`)

- `UI_MANIFEST.md` — full visual/design spec (layout, color tokens, typography, component
  inventory) intended to let an agent or developer reconstruct the UI from scratch.
- `Project-Tracker.md` — running session log of changes, current version, and history
  reconstructed from git log.
- Bugs, features and enhancements are tracked only in DEV-Hub (project `pi-hub`, id 24). There are no local tracker files.
- `READ-ME.dev-hub-logging.md` — playbook for adding DEV-Hub auto-logging / a "Report to
  DEV-Hub" menu to an app; evaluated and skipped for this repo (see Ecosystem context above).


---

## Claude Code — cross-project scope policy

- Claude Code working in this project may **modify only files inside this project's own
  directory** (`~/projects/<this-project>/`), or other locations explicitly documented
  elsewhere in this file as maintained by this project (e.g. a deploy target).
- Claude Code must **not modify files belonging to any other project** under `~/projects/`.
- Claude Code **may read** other projects' files freely (integration context, debugging
  cross-hub calls, etc.) — reading is always allowed; only writes are restricted.
- If a change in another project turns out to be necessary, don't make it directly from
  here. Instead, record what's needed (what, why, where) in that other project's
  `.claude/memory.md` (or `CLAUDE.md`) so Claude Code picks it up automatically the next
  time that project is opened — or flag it to the user to action themselves.
- This file (and `.claude/memory.md`, imported above) is read automatically at the start
  of every Claude Code session opened in this project.
