---
artefact: build
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 1
status: final
based_on: [plan-v1.md]
---

# Build: [510] Pi-Hub agent client API key management

## What was built

| Plan step | Built as | Notes |
|---|---|---|
| 1 Migration | `agent/db.py`: `agent_client_keys` table added to `_SCHEMA` (run by SQLite and by the SQL-Hub backend, which uses the same statement list). | Additive, `CREATE TABLE IF NOT EXISTS`. No existing table changes. |
| 2 Key module | `agent/client_keys.py`: `generate_key` (`pha_` + 32 bytes), `hash_key` (SHA-256), `create`, `list_keys`, `get`, `find_by_hash`, `revoke` (idempotent), `delete` (refused unless revoked), `rotate`, `touch_last_used` (at most one write a minute). | Plan named `lookup_by_hash`; built as `find_by_hash`. |
| 3 Rate limit | `agent/rate_limit.py`: `RateLimiter.check(key_id, rate_per_min, now)` token bucket, per process. | Plan named `TokenBucket`; built as a bucket inside the limiter. A changed rate starts a fresh bucket. |
| 4 Auth | `agent/auth.py`: `authenticate(api_key, admin, db, ip)` checks environment keys first, then managed keys by hash. `require_read` and `require_admin` take the database from `request.app.state.db`. `ws_authenticate` uses the same path. | **Deviation:** `verify_key` keeps its original signature (environment keys only), because the existing tests call it directly. The managed-key check lives in `authenticate`. |
| 5 Admin routes | `agent/routes_keys.py`: `POST/GET /api/keys`, `POST /api/keys/{id}/revoke`, `DELETE /api/keys/{id}`, `POST /api/keys/{id}/rotate`. All `require_admin`. Mounted in `agent/app.py`. | Values are returned once (create and rotate only). |
| 6 Audit | Actor is `key:<id>` for managed keys and `env:<tier>` for environment keys. Rows for `key.create`, `key.revoke`, `key.delete`, `key.rotate`, and `auth.denied` for a known managed key (revoked, rotated-out, tier, rate-limited). Unknown keys write no row (narrower scope, as approved). | Audit rows hold the key id and last four, never the value (tested). |
| 7 Config | `agent/config.py`: `DEFAULT_RATE_PER_MIN = 120`, `MAX_RATE_PER_MIN = 6000`, `MAX_OVERLAP_MINUTES = 1440`. | |
| 9 Version | `agent/__init__.py` 0.3.4 to 0.4.0. UI unchanged (no `ui-` bump). | |

**Added beyond the plan:**
- `nginx/templates/default.conf.template`: `/api/keys` and `/api/keys/{id}(/revoke|/rotate)` added to the admin allowlist. The allowlist test (`test_every_admin_rest_route_is_on_the_admin_allowlist`) failed without it, which is the check working. Without this, the console could not manage keys.
- WebSocket: a rate-limited header key closes with 4429; any other failure closes with 4401.

**Not in Build (Document stage, per plan step 8):** `docs/AGENT.md` key API section, `docs/ACCESS-ALIGNMENT_v001.md` A3 tick, `.claude/memory.md`.

## Tests written

Agent suite: **69 passed** (49 existing, 20 new). No live services. In-memory SQLite.

- `agent/tests/test_client_keys.py` (11): hash-only storage and no value in listings; revoke idempotent; delete needs revoke; rotate overlap then refusal; managed read key refused on admin (403); managed admin key passes; revoked key 401 on both tiers; unknown and missing keys 401; environment keys not rate limited; managed 429 with `Retry-After`; limiter burst, refill and isolation; changed rate starts fresh.
- `agent/tests/test_routes_keys.py` (9): create returns value once and list never does; managed read key cannot manage keys (403); environment read key cannot (403); delete active 409, revoked 204, then 404; rotate returns new value and old key is `rotating`; overlap 0 revokes at once; unknown id 404; bad tier, bad limit and overlap 422; audit rows exist and hold no value.
- `agent/tests/test_ws_auth.py`: the database fixture now calls `connect()`. The lookup reads the key table, so an unconnected database raises. Both existing WebSocket tests pass.

Node suite: **12 passed** (unchanged; no UI change). `npm run check:keys`: no literal keys in `dist` or `src`.

## Deviations from the approved plan
1. `verify_key` signature kept (environment keys only). `authenticate` carries the managed-key check. Reason: existing tests call `verify_key` directly, and changing it would widen the change without benefit.
2. `/api/keys` added to the nginx admin allowlist (see above).
3. The rate-limit error on WebSocket is 4429 (the plan did not name a code).

## Open for Verify
- The Pi `.env` and the SQL-Hub backend: the new table is created on start. Confirm the Pi's SQLite/SQL-Hub path before deploy (see Deploy gates; a schema change needs a backup per deploy-pi-hub).
- Live check of key create/revoke/rotate through the console on the Pi.
