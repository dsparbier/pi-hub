---
artefact: scope
item: bug-928
ref: "[928] Pi-Hub console ships default agent keys in the browser bundle"
project: pi-hub
version: 2
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: scope-v1.md
based_on: [scope-v1.md]
created: 2026-12-14T18:20:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [928] Pi-Hub console ships default agent keys in the browser bundle

## Problem or goal
The console bundle ships literal keys: the agent read and admin keys in `src/config/fleet.js:28-29`, and seven service keys (lines 45-87). The browser sends the agent admin key itself (`src/fleet/useAgent.js:52,96`), and calls the service APIs directly with their keys. Anyone who loads the console holds the keys. Goal: no key in the bundle or the browser, using one pattern for every console and agent.

Answers (2026-12-14): Q1 is Mode A for every console and agent (FLEET-ACCESS-STANDARD 9.2): the UI's own server holds the key and forwards the call. Q2: also remove the seven service keys. Key rotation stays deferred (dev environment).

## Current state (as-is)
- `src/config/fleet.js` line 28-29: `AGENT.readKey` and `AGENT.adminKey` default to literals; both can be overridden from `localStorage['fleet.console.keys']`.
- Lines 45, 52, 59, 66, 73, 80, 87: `apiKey: K('<service>', '<literal>')` for sql-hub, dev-hub, ai-hub, fin-hub, invest-hub, knowledge-hub, tool-hub. The browser calls each service at `http://pi-hub.local:<port>` directly (`adminBase`), so the key travels from the browser.
- `nginx.conf` `location /agent/` (line 30) forwards the browser's own `X-API-Key`; it injects nothing. The console image is `nginx:1.27-alpine` with a static build (`Dockerfile`) and no template step, so it cannot read keys from its environment today.
- `agent/auth.py:ws_authenticate` requires the key in the first WebSocket frame. Browsers cannot set WebSocket headers, so a proxy-held key cannot be sent this way.
- `agent/app.py:44-46` and `agent/config.py:37-38`: the agent needs `AGENT_READ_KEY` and `AGENT_ADMIN_KEY`, set from `.env` (`docker-compose.yml:40-41`).
- The agent publishes no port; its only ingress is the console nginx (`docker-compose.yml` comments).

## In scope
1. **Console proxy (Mode A).** The console nginx forwards `/agent/` and each of the seven service paths, and adds the server-held key. The keys reach nginx from the container environment at start, through an nginx template (`/etc/nginx/templates/*.template`, rendered with envsubst by the official image). The image gains no key; compose passes the keys from `.env`.
2. **Tier by path.** nginx sends the agent read key by default and the admin key only on paths in an admin allowlist. The allowlist is written from the agent's route tiers (`require_admin` routes), not typed by hand.
3. **WebSocket through the proxy.** `ws_authenticate` also accepts the key from an `X-API-Key` header on the upgrade request, which only the console nginx can set (the agent has no published port). The first-frame method stays for direct callers.
4. **Client code.** `src/config/fleet.js` loses every literal and every `keyOverrides` read for these keys. `src/fleet/useAgent.js` stops sending a key. Service calls use the console's own paths (`/api/<service>/...`), not `${HOST}:<port>`.
5. **Start-up check.** The console nginx template renders only if the required key variables are set; a missing key stops the container with a clear message.
6. **Tests and checks.** Listed under acceptance criteria.

## Out of scope
- Rotating any key: deferred (decided 2026-12-14, dev environment).
- Removing the browser key overrides (`fleet.console.keys`) as a separate UI feature: [607] Pi-Hub console removes browser key overrides (fleet.console.keys). Its keys are removed in this item; the override UI, if any, is [607].
- Managed client keys and managed console-scope keys: [510] Pi-Hub agent client API key management (planned, not built). This item uses the environment keys as the server-held keys; a later change points the console at a managed console-scope key from [510].
- Console connection panel: [504] Console connection panel in Settings > Access (Mode A / Mode B).

## Acceptance criteria
1. The built bundle (`dist/`) contains no literal agent key and no literal service key. A check script scans the build output and fails on any hit (test).
2. The browser sends no `X-API-Key` for `/agent/` or any service path: the console client code has no key read, and no request is built with a key (test on `useAgent.js` and the service client).
3. nginx adds the agent read key to `/agent/` requests, and the admin key only on allowlisted admin paths. The allowlist matches the agent's `require_admin` routes (test: the rendered config and the route list agree).
4. A WebSocket stream through `/agent/` authenticates from the proxy header; a direct connection with a valid first frame still authenticates; a connection with neither is closed with 4401 (existing and new tests in `agent/tests/test_ws_auth.py`).
5. The console container refuses to start when a required key variable is missing, and says which one (test on the template render step).
6. The agent still refuses to start unless `AGENT_READ_KEY` and `AGENT_ADMIN_KEY` are set and differ (existing test, kept passing).
7. A rejected key shows "Key rejected" in the console with no key value in the message (test).
8. No key value appears in the repository or the image: a check scans tracked files for each key literal (test).

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Console proxy | `nginx.conf` → `nginx/templates/default.conf.template` | Proxy `/agent/` and seven service paths with server-held keys; admin allowlist. |
| Image | `Dockerfile` | Template directory and the start-up key check. |
| Compose | `docker-compose.yml` | Pass read/admin agent keys and the seven service keys to the console container from `.env`. |
| Client | `src/config/fleet.js`, `src/fleet/useAgent.js`, service client calls | Remove literals and key reads; use console-relative paths. |
| Agent | `agent/auth.py` (`ws_authenticate`), `agent/tests/test_ws_auth.py` | Accept proxy-header key on upgrade. |
| Checks and tests | `scripts/check-no-key.mjs` (new), console tests | Bundle scan, config-render test, key-literal scan. |
| Docs | `docs/AGENT.md`, `.claude/memory.md`, `docs/ACCESS-ALIGNMENT_v001.md` | Describe Mode A for pi-hub. |

## Dependencies
| Dependency | Status | Contract | Provider | Needed for | Action |
|---|---|---|---|---|---|
| Agent WebSocket and HTTP auth | available | `agent/auth.py` | pi-hub | Auth through the proxy | use |
| Service keys in the central secrets file | available | `~/projects/.claude/.secrets` (read at deploy) | fleet | Keys for the seven services in `.env` on the Pi | use |
| Seven service paths on the console proxy | pending | Each service's own API path | each service | Browser calls through `/api/<service>/` | question |
| Managed console-scope key | pending | [510] Pi-Hub agent client API key management | pi-hub | Later: replace the env key with a managed key | none for this item |

Service path contracts are not written down yet. Plan must read each service's route prefix before writing the proxy locations.

## Constraints and fleet rules that apply
- FLEET-ACCESS-STANDARD 9.1 (run-time config, no key in a bundle or build variable), 9.2 (Mode A), 9.5 (one API client module), 9.7 (tests and the build check, `check-no-key`).
- Keys come from the central secrets file at deploy time and are never written into a repo file.
- HTTP only between containers; the console proxy is the only ingress for the agent.
- Cross-project: changes stay in `~/projects/pi-hub`. The seven service-side paths are not changed here.

## Risks
- **Admin reach.** Under Mode A, any browser that can reach the console gets the server's admin key on admin paths. Mitigation: the console stays LAN-only; admin scope is tiered (see [510] for managed tiers). Recorded as the accepted risk for Q1.
- **Seven proxy locations.** Each service has its own paths and may stream. Effect: more config to get wrong. Plan lists them and tests each.
- **Missing key at start.** A deploy without `.env` values stops the console. Effect: the console is down until keys are set. Intended, so a deploy never runs with an open proxy.
- **Proxy header spoofing.** A client that reaches the agent directly could send `X-API-Key`. Mitigation: the agent publishes no port and sits only on the compose network behind nginx.

## Questions
None.

## Fast path
not eligible: the change touches auth, proxy config, compose and several services; it is not a small change.
