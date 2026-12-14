---
artefact: scope
item: bug-928
ref: "[928] Pi-Hub console ships default agent keys in the browser bundle"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-14T17:55:22Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [928] Pi-Hub console ships default agent keys in the browser bundle

## Problem or goal
The console bundle contains literal default keys, and the admin key is sent from the browser to the pi-hub-agent. Anyone who loads the console gets the keys, and the admin key reaches every browser. The goal is to keep keys server-side and stop the admin key being sent from the browser. Key rotation is not part of this item: it is deferred (decided 2026-12-14, dev environment).

## Current state (as-is)
- `src/config/fleet.js:28-29` defines `AGENT.readKey` as `pi-hub-agent-read-key` and `AGENT.adminKey` as `pi-hub-agent-admin-key`. Both are literals in the bundle, and each can be overridden from `localStorage['fleet.console.keys']`.
- The same file also holds literal keys for the other services (lines 45, 52, 59, 66, 73, 80, 87): `super-secret-key` (sql-hub, fin-hub, invest-hub, knowledge-hub), `test-devhub-key` (dev-hub), `admin-super-secret-key` (tool-hub) and an empty key (ai-hub).
- `src/fleet/useAgent.js:52` sends `X-API-Key` from the browser (admin key for admin calls, read key otherwise). `useAgent.js:96` sends the key as the first WebSocket frame.
- `nginx.conf` (`location /agent/`, line 30) passes the browser's own `X-API-Key` through. It injects nothing.
- The console image is a static build served by `nginx:1.27-alpine` (`Dockerfile`). It has no runtime environment and no template step, so it cannot read a key from its environment today.
- The agent itself reads `AGENT_READ_KEY` and `AGENT_ADMIN_KEY` from its environment (`agent/config.py:37-38`), and `agent/app.py:44-46` refuses to start unless both are set and differ. Those values are set in `docker-compose.yml:40-41` from `.env`.
- Docs and code agree on this: `docs/ACCESS-ALIGNMENT_v001.md` A1 names this item.

## In scope
- Remove the literal default keys from the bundle (the agent keys, and the other service keys in `fleet.js`, if Question Q2 says so).
- Stop the browser holding the agent admin key, in line with the answer to Question Q1.
- Keep the agent's own startup check (both keys set, and different).
- Tests for the chosen auth path, and a check that no key literal remains in the built bundle (`ACCESS-ALIGNMENT_v001.md` section 5).

## Out of scope
- Rotating the default keys: deferred (decided 2026-12-14, dev environment).
- Removing the browser key overrides (`fleet.console.keys`): [607] Pi-Hub console removes browser key overrides (fleet.console.keys).
- Managed client keys for the agent: [510] Pi-Hub agent client API key management.
- Console connection panel: [504] Console connection panel in Settings > Access (Mode A / Mode B).

## Acceptance criteria
<!-- Drafted now; written to the DEV-Hub item at the planned gate. Wording follows Question Q1 and Q2. -->
1. The built console bundle contains no literal agent key and no literal key for any service, checked by a test that scans `dist/` (test).
2. The admin key is never sent from the browser: no request or WebSocket frame from the console carries a key value from the bundle (test).
3. Console requests to `/agent/` are authorised with keys held server-side, according to the answer to Question Q1 (test on the nginx config and on the console client).
4. The agent still refuses to start unless `AGENT_READ_KEY` and `AGENT_ADMIN_KEY` are set and differ (existing test, kept passing).
5. A rejected key shows a clear message in the console, not a silent failure (test).
6. No key value is written to the repository or to the image. Keys reach the console container at run time from `.env` (check in review and by test).

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Console config | `src/config/fleet.js` | Remove literal keys; keys come from a runtime source, not the bundle. |
| Console client | `src/fleet/useAgent.js` | Send keys according to Q1; no admin key from the bundle. |
| Console proxy | `nginx.conf`, `Dockerfile` | Inject server-side keys for `/agent/` (nginx template reading env), per Q1. |
| Compose | `docker-compose.yml` | Pass `AGENT_READ_KEY` (and admin key, if Q1 needs it) to the console container. |
| Tests | new tests under `src/` and a bundle-scan check | Cover the auth path and the bundle scan. |
| Docs | `docs/AGENT.md`, `.claude/memory.md` | Describe the new key path. |

## Dependencies
| Dependency | Status | Contract | Provider | Needed for | Action |
|---|---|---|---|---|---|
| pi-hub-agent accepts the first-frame WebSocket key and the `X-API-Key` header | available | `agent/auth.py` | pi-hub | WebSocket and HTTP auth from the console | use |

## Constraints and fleet rules that apply
- FLEET-ACCESS-STANDARD section 9.2: the admin key never reaches the browser; the console holds platform keys server-side (Mode A).
- No secret values in the repository, the bundle, settings files or commits. Keys come from `.env` (central secrets rule).
- The console is a LAN-only admin tool. Auth still matters, because the agent can start, stop and open a shell in containers (`ENABLE_EXEC`).
- Tests run without live services (fleet test rule). The agent's existing test suite runs in its own venv.
- Dev environment: the rotation is held, but the code change must not depend on it.

## Risks
- If Q1 option (a) is chosen, every LAN browser gets admin rights to the agent, including exec. Effect: higher blast radius.
- Injecting keys in nginx moves them into the proxy configuration. Effect: keys must come from env through an nginx template, never from the repo.
- WebSocket auth: nginx cannot inject into the first frame, so the WebSocket path needs its own auth design in Plan.

## Questions
- Q1: how the browser is authorised against the agent once the keys leave the bundle.
- Q2: whether the seven other service keys in `fleet.js` are included in this fix.

## Fast path
not eligible: the change touches auth, proxy config and compose, and it has open questions.
