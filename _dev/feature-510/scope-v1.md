---
artefact: scope
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-14T18:05:30Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [510] Pi-Hub agent client API key management

## Problem or goal
`agent/auth.py` checks one fixed read key and one fixed admin key, both from environment variables. There is no key list, no name, no per-key limit and no way to revoke one caller without changing the whole pair. FLEET-ACCESS-STANDARD sections 1, 2 and 4 require managed client keys: a name, a tier, a rate limit, a status, a masked last four, shown once, revoke before delete, and rotate. This item adds them. It is part of the access alignment (A3, `docs/ACCESS-ALIGNMENT_v001.md`).

## Current state (as-is)
- `agent/auth.py:verify_key` compares the caller's `X-API-Key` against `cfg.admin_key` and `cfg.read_key` with `secrets.compare_digest`. Tiers are `read` and `admin`. Admin-only routes return 403 to a valid read key.
- `agent/auth.py:ws_authenticate` takes the same two keys from the first WebSocket frame. The file states there is "no key store, no rate limiter, no dev bypass".
- `agent/config.py:37-38` reads `AGENT_READ_KEY` and `AGENT_ADMIN_KEY` from the environment. `agent/app.py:44-46` refuses to start unless both are set and differ.
- `agent/db.py` already stores data in SQL-Hub when `SQL_HUB_URL` is set (`open_database`, `SqlHubDatabase`). The schema is in `CREATE TABLE` statements at lines 40-90. There is no key table.
- `agent/routes_*.py` use `Depends(require_read)` and `Depends(require_admin)`. Tests are in `agent/tests/test_auth.py` and `test_ws_auth.py`, `test_ws_admin_auth.py`.
- There is no key management UI in the console. Settings > Access does not exist in `src/` yet ([504] Console connection panel in Settings > Access, Mode A / Mode B, is a separate item).
- Docs and code agree: `docs/AGENT.md` describes the two env keys.

## In scope
- A key store for managed client keys, in SQL-Hub (fleet default for data; the agent already uses it). Each key holds: name (unique), tier, requests-per-minute limit, status (active, revoked), created time, masked last four, and a hash of the key value. The plain value is never stored.
- Key lifecycle: create (value shown once in the response), list (masked only), revoke (immediate, status revoked), delete (only after revoke, confirmed), rotate (new value; the old value keeps working until the new one is first accepted).
- Per-key rate limit, enforced in the agent, returning 429 with the key's limit.
- `require_read`, `require_admin` and `ws_authenticate` accept a managed key as well as the environment keys, through one lookup function.
- Admin-tier endpoints to manage keys (create, list, revoke, delete, rotate), protected by `require_admin`.
- Tests (below) and documentation (`docs/AGENT.md`).

## Out of scope
- Browser key handling and the default keys in the bundle: [928] Pi-Hub console ships default agent keys in the browser bundle (in progress: `_dev/bug-928`).
- Console connection panel and Settings > Access UI: [504] Console connection panel in Settings > Access (Mode A / Mode B). This item exposes API endpoints only, unless Question Q4 says otherwise.
- Removing browser key overrides: [607] Pi-Hub console removes browser key overrides (fleet.console.keys).
- Rotating the environment keys: deferred (decided 2026-12-14, dev environment).
- Platform keys the agent uses to call other services: the agent's own SQL-Hub key stays an environment setting.

## Acceptance criteria
<!-- Written to the DEV-Hub item at the planned gate. Wording follows the answers to Q1 to Q4. -->
1. A managed key can be created with a unique name, a tier and a requests-per-minute limit. The response contains the value once; a later list shows only the masked last four characters (test).
2. A managed key can be used in `X-API-Key` (HTTP) and in the first WebSocket frame, and gets only the access of its tier. A read key on an admin route returns 403; an unknown key returns 401 (test for each).
3. The plain key value is not stored: the stored row holds a hash only (test on the stored row).
4. Revoke takes effect at once: the next request with that key returns 401 (test).
5. Delete is refused for an active key; it succeeds after revoke (test).
6. Rotate issues a new value; the old value keeps working until the new value is first accepted, then stops (test).
7. Requests above the key's requests-per-minute limit return 429, and requests within it succeed (test).
8. A duplicate name is refused and nothing changes (test). A failure path is covered: SQL-Hub unreachable returns a clear error and refuses managed keys, while the environment keys still work (test).
9. The agent still refuses to start unless `AGENT_READ_KEY` and `AGENT_ADMIN_KEY` are set and differ (existing test, kept passing).
10. No key value is written to a log line or an error message (test on a rejected request).

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Key store | `agent/db.py` (new table), `agent/keys.py` (new module) | Table for managed keys; create, list, revoke, delete, rotate, lookup by hash. |
| Auth | `agent/auth.py` | `verify_key` and `ws_authenticate` consult managed keys after the environment keys. |
| Rate limit | `agent/ratelimit.py` (new), `agent/auth.py` | Per-key token bucket, in-process. |
| Routes | `agent/routes_keys.py` (new), `agent/app.py` | Admin key endpoints, router registered. |
| Config | `agent/config.py` | Optional setting for the rate-limit window, default 60 s. |
| Tests | `agent/tests/test_keys.py` (new), `test_auth.py`, `test_ws_auth.py` (extended) | Acceptance criteria 1 to 10. |
| Docs | `docs/AGENT.md`, `.claude/memory.md` | Describe key management and the bootstrap keys. |

## Dependencies
| Dependency | Status | Contract | Provider | Needed for | Action |
|---|---|---|---|---|---|
| SQL-Hub (key table storage) | available | SQL-Hub `/query/read` and `/query/write` (`agent/sql_hub_client.py`) | sql-hub | Storing key records | use |
| Console key model (how the console authenticates) | pending | Depends on the answer to [928] Pi-Hub console ships default agent keys in the browser bundle, Question Q1 (`_dev/bug-928`) | pi-hub | Whether the console uses a managed console-scope key | question |
| DEV-Hub | none | — | — | — | none |

## Constraints and fleet rules that apply
- FLEET-ACCESS-STANDARD §1 (key types), §2 (masked, shown once, revoke before delete, never in a URL or a log), §4 (create, use, rotate, revoke), §7 (tests), §9.6 (API accepts the key in `X-API-Key` only; 401 for missing or unknown, 403 for wrong tier, neither repeats the key).
- Data goes to SQL-Hub, not a local database (fleet SQL data default).
- A key value is never in a URL (the WebSocket first-frame rule stays).
- Tests run without live services: SQL-Hub is faked in tests.
- Cross-project: changes stay in `~/projects/pi-hub`.

## Risks
- A bug in the lookup could lock out every caller, including the console. Effect: high. Mitigation: the environment keys stay as the bootstrap path, and acceptance criterion 8 covers the SQL-Hub outage.
- In-process rate limits reset on restart and are per container. Effect: a limit can be exceeded after a restart. Acceptable for a LAN admin tool; Q2 asks about it.
- The key hash must not be reversible. A plain hash of a random key (32 bytes) is sufficient; a slow hash is not needed for random keys.
- Concurrent rotate and revoke could leave two valid keys for one name. Mitigation: one row per key, names unique.

## Questions
- Q1: tiers and break-glass.
- Q2: where the rate limit is enforced.
- Q3: expiry dates now or later.
- Q4: API only, or an admin UI in this item.

## Fast path
not eligible: the change adds a table, auth paths and new routes, and it has open questions.
