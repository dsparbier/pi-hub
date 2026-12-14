---
artefact: plan
item: bug-928
ref: "[928] Pi-Hub console ships default agent keys in the browser bundle"
project: pi-hub
version: 1
status: draft
based_on: [scope-v2.md]
---

# Plan: [928] Pi-Hub console ships default agent keys in the browser bundle

## Stubs
No stubs: all dependencies available. The seven service upstreams are reached at their host addresses (see Approach); no stand-in is used.

## Approach
Mode A (FLEET-ACCESS-STANDARD 9.2): the console's own nginx holds the keys and adds them to forwarded calls. The browser sends no key.

Findings from reading the code, which change the scope:
- The console calls only two service paths per migrated backend: `/api/admin/health` (`src/fleet/useFleetHealth.js:55`) and `/api/admin/config` (`src/fleet/FleetConsole.jsx:119`, a new-tab link). The proxy therefore needs two locations per service, not a general pass-through.
- The agent calls are `agentFetch` (`src/fleet/useAgent.js:52`) and the WebSocket first frame (`useAgent.js:96`). The browser stops sending a key; nginx adds `X-API-Key`.
- Upstreams: the services publish host ports (`${HOST}:1234`, `:38103`, etc.). The console container reaches them at the Pi host address from an env variable per service, not through the compose network.
- Keys: `AGENT_READ_KEY` and `AGENT_ADMIN_KEY` come from `.env` (already required by `docker-compose.yml:40-41`). The seven service keys are added to `.env` at deploy, from the central secrets file. Nothing is written into a repo file.

Rejected:
- Serve the keys from a `/config.json` endpoint: the key reaches the browser again.
- Keep the keys in the bundle but rotate them: rotation is deferred (D7), and the bundle would still hold them.

Ordering with feature-510: this item changes `agent/auth.py` (accepting the proxy `X-API-Key` on WebSocket upgrade). feature-510 Build starts after this item is merged, and builds on its result.

## Steps
1. **Template.** Replace `nginx.conf` with `nginx/templates/default.conf.template`. The official image renders `/etc/nginx/templates/*.template` with envsubst at start. Keep the existing gzip, static cache and SPA `try_files`. Done when `nginx -t` passes on the rendered config (tested in the verify step with a rendered sample file).
2. **Agent location.** In the template, keep `location /agent/` and add `proxy_set_header X-API-Key ${AGENT_READ_KEY};` for every request. Add a second location `/agent/admin/` (rewritten to `/agent/`) with `${AGENT_ADMIN_KEY}`, used by the admin calls only (container control, images, exec). Done when the rendered config has both locations and the header values come from the variables.
3. **Service locations.** For each of sql-hub, dev-hub, ai-hub, fin-hub, invest-hub, knowledge-hub, tool-hub: `location = /svc/<id>/api/admin/health` and `location = /svc/<id>/api/admin/config`, each with `proxy_pass http://${SVC_<ID>_UPSTREAM}` and `X-API-Key ${SVC_<ID>_KEY}`. Done when the rendered config has 14 service locations and each uses its own variables.
4. **Start-up check.** `docker-entrypoint` extra script at `/docker-entrypoint.d/10-require-keys.sh` (a file in the image): exits non-zero with the missing variable's name, if any required key or upstream variable is empty. Done when the script exits 1 naming the variable when one is unset.
5. **Compose.** `docker-compose.yml`: pass the two agent keys and the seven service keys and upstreams to the console container from `.env`, with `:?` required syntax as the agent service already uses. Done when `docker compose config` resolves with `.env` values and fails without them.
6. **Client.** `src/config/fleet.js`: remove every literal (lines 28-29, 45, 52, 59, 66, 73, 80, 87) and the `keyOverrides` / `K()` reads. `adminBase` becomes a console-relative path (`/svc/<id>`). `src/fleet/useAgent.js`: remove the `X-API-Key` header and the first-frame `key` field; send `{type:'auth'}` only if the agent still requires it, otherwise send no frame (decided in Build against the header path). `useFleetHealth.js`: remove the `headers` key. `FleetConsole.jsx:119`: link to the console-relative path. Done when the client has no key read or key string.
7. **Agent WebSocket.** `agent/auth.py` `ws_authenticate`: accept the key from the `X-API-Key` header on the upgrade request first (the proxy sets it); keep the first-frame path for direct callers. Close 4401 when neither is valid. Done when both paths are tested.
8. **Checks.** `scripts/check-no-key.mjs` (new): scans `dist/` and tracked files for each literal key value from the old `fleet.js` and fails on any hit. Wire into `npm test` (tests the build output, no network).
9. **Docs.** `docs/AGENT.md`, `docs/ACCESS-ALIGNMENT_v001.md` (A1 ticked), `.claude/memory.md`, and the Pi-Hub `.env` example.

## Test cases
| Test | Step | Behaviour | Failure path |
|---|---|---|---|
| check-no-key scans dist and tracked files | 8 | no literal key found | a literal present fails the test |
| rendered nginx config has agent and 14 service locations | 1-3 | locations and header variables present | missing variable fails the render test |
| entrypoint script exits 1 naming an unset variable | 4 | clear message | empty upstream variable fails |
| compose config resolves with .env values | 5 | variables present | missing `.env` value fails |
| client source has no key read or literal (useAgent, useFleetHealth, fleet.js) | 6 | grep-based test | a `K(` or literal fails |
| ws_authenticate accepts header key | 7 | upgrade with valid header connects | invalid header closes 4401 |
| ws_authenticate still accepts first frame | 7 | existing direct-caller test passes | no key closes 4401 |
| existing agent auth tests pass unchanged | 7 | regression | n/a |

## Data, API and config changes
- Console container env: `AGENT_READ_KEY`, `AGENT_ADMIN_KEY`, and for each of the seven services `SVC_<ID>_KEY` and `SVC_<ID>_UPSTREAM`. Set in `.env` at deploy from the central secrets file.
- No API change, no schema change.

## Versioning
- Console UI: patch bump (UI 1.8.2 to 1.8.3). The config change ships in the UI image.
- Agent API: patch bump (0.3.3 to 0.3.4), for the header path in `ws_authenticate`.
- Tags: `ui-v1.8.3` and `api-v0.3.4`. Carries the fleet UI/API versioning standard.

## Documentation to update (Document stage)
- `docs/AGENT.md`, `docs/ACCESS-ALIGNMENT_v001.md`, `.claude/memory.md`, `.env.example`.
- EA artefacts: skipped (no architecture change in the pi-hub component model).

## Estimate and priority
Estimate 3, priority high (security: default keys in the bundle).

## Risks and rollback
- Upstream addresses: if the console container cannot reach a service's host port, its health panel shows that service down. Mitigation: verify each upstream from the container in Verify.
- The admin link (`/api/admin/config`) opens in a new tab through the proxy, so it sends the key server-side. Accepted.
- Mode A risk: a browser that reaches the console gets the server's keys on proxied calls. Accepted (Q1); the console stays LAN-only.
- Rollback: revert the commit and redeploy the previous UI and API tags. The `.env` additions can stay.
