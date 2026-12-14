---
artefact: build
item: bug-928
ref: "[928] Pi-Hub console ships default agent keys in the browser bundle"
project: pi-hub
version: 1
status: final
based_on: [plan-v1.md]
---

# Build: [928] Pi-Hub console ships default agent keys in the browser bundle

## Steps done
| Plan step | Ready | Files | Notes |
|---|---|---|---|
| 1 Template | yes | `nginx/templates/default.conf.template` (new), `nginx.conf` (removed) | Keeps gzip, static cache, SPA routing and the resolver. |
| 2 Agent location | yes | same template | Read key on `/agent/`; admin key on an allowlist of admin paths, mirroring the agent's admin routes. |
| 3 Service locations | yes | same template | 7 services × health and config = 14 exact locations. |
| 4 Start-up check | yes | `nginx/10-require-keys.sh` (new) | Names the missing variable only. `SVC_AI_HUB_KEY` is optional (fleet config is empty). |
| 5 Compose | yes | `docker-compose.yml` | Keys `:?`-required; upstreams default to `host.docker.internal:<port>`; `extra_hosts` added. |
| 6 Client | yes | `src/config/fleet.js`, `src/fleet/useAgent.js`, `src/fleet/useFleetHealth.js`, `src/fleet/agent/Containers.jsx` | No key read or literal. Admin path selection is by nginx, not the client. |
| 7 Agent WebSocket | yes | `agent/auth.py`, `agent/tests/test_ws_auth.py` | `X-API-Key` on the upgrade is checked first; the first-frame path is kept. |
| 8 Checks | yes | `scripts/check-no-key.mjs` (new), `Dockerfile` | Scanner compares SHA-256 digests of tokens, so it holds no key. Runs in the image build on `dist`. |
| 9 Docs | deferred | — | Done in Document. |

## Tests written
| Test | Plan case | Result locally | Run against old code? |
|---|---|---|---|
| `tests/check-no-key.test.mjs` (3) | check-no-key scans dist and tracked files | pass | not run against old code |
| `tests/nginx-template.test.mjs` (4 render + 2 start-up) | rendered config; start-up check | pass | not run against old code |
| `tests/fleet-config.test.mjs` (2) | client has no key fields | pass | not run against old code |
| `agent/tests/test_ws_auth.py` (2 new) | header accepted; bad header 4401 | pass | not run against old code |
| `agent/tests/test_nginx_admin_allowlist.py` (2) | allowlist matches admin routes; no read route on it | pass | n/a (new guard) |

Agent suite: 47 passed (`.venv/bin/python -m pytest`). UI: `npm test` 11 passed. `vite build` succeeds, and `check:keys` reports no literal key in `dist` or `src`.

## Deviations from the plan
- Plan step 6 left open whether the WebSocket still sends a first frame. Decided: no frame. nginx supplies the header, and the agent accepts it. Within the plan's intent; no scope change.
- The admin allowlist is a path regex in nginx, not a parsed list from the agent at build time. The agent test keeps the two in step.

## Findings outside this item
- `docker-compose.yml`: `pi-hub-agent` uses `host.docker.internal` for SQL-Hub; this item follows that pattern for the services. No separate item filed.

## Note
The nginx start-up check relies on the image's entrypoint stopping when a script exits non-zero. Verify confirms this in the container.
