---
artefact: plan
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 1
status: draft
based_on: [scope-v2.md]
---

# Plan: [510] Pi-Hub agent client API key management

## Stubs
No stubs: all dependencies available. bug-928 is pending, but it is a sequencing constraint, not a contract this item stands in for (see Approach).

## Approach
Managed keys live in one table, `agent_client_keys`, in the agent's own database (SQL-Hub in production, SQLite fallback in tests). Only the SHA-256 hash and last four characters are stored. A key value is returned once, at create or rotate, and never logged.

Verification stays one function. `verify_key` and `ws_authenticate` first check the two environment keys (unchanged), then look up the presented key's hash in the table. The lookup runs on every request, so revocation takes effect at once with no cache. Managed keys are rate limited per key by an in-process token bucket with an injected clock. Environment keys are not limited, so the console and break-glass cannot be locked out.

Sequencing with bug-928: bug-928 changes the WebSocket auth to accept the proxy `X-API-Key` header and changes the console client. Both items touch `agent/auth.py`. bug-928 Build runs first and is merged to `main`; this item builds on its result and must keep its header path with a test covering both paths.

Rejected:
- Keys as hashed-and-salted per row with bcrypt: slower on every request, no gain for 256-bit random tokens.
- Redis or an external limiter: no new service (HTTP only, fleet default is SQL-Hub).
- Keys in a file in the image: breaks the no-key-in-image rule.

## Steps
1. **Migration.** `agent/db.py`: add `agent_client_keys` (id, name, tier, key_hash UNIQUE, last4, rate_per_min, status, created_at, revoke_at, revoked_at, last_used_at) to the schema run by both `Database` and `SqlHubDatabase`. Done when a fresh database and an existing one both end with the table, and the migration is idempotent.
2. **Key module.** New `agent/client_keys.py`: `generate_key()` (prefix `pha_` + `secrets.token_urlsafe(32)`), `hash_key()`, `create`, `list_keys`, `lookup_by_hash`, `revoke` (idempotent), `delete` (refuses non-revoked), `rotate` (new key, old set `rotating` with `revoke_at`), `touch_last_used`. Done when each function has a unit test on the SQLite fallback.
3. **Rate limit.** New `agent/rate_limit.py`: `TokenBucket(rate_per_min, clock)` and `RateLimiter.check(key_id, rate_per_min) -> (allowed, retry_after_s)`. Done when burst, refill and per-key isolation are tested with a fake clock.
4. **Auth.** `agent/auth.py`: `require_read` and `require_admin` take `Request` and read the database from `request.app.state.db`. `verify_key(api_key, admin, db, limiter, now)` returns `(tier, key_id)`: env key first, then managed key (must be `active`, or `rotating` with `revoke_at` in the future). Tier check unchanged. Over the limit raises 429 with `Retry-After`. `ws_authenticate` uses the same function and keeps 4401. Done when every existing auth test still passes unchanged.
5. **Admin routes.** New `agent/routes_keys.py`: `POST /api/keys`, `GET /api/keys`, `POST /api/keys/{id}/revoke`, `DELETE /api/keys/{id}`, `POST /api/keys/{id}/rotate`, all `require_admin`. Mount in `agent/app.py`. Done when each route has a happy-path and failure-path test.
6. **Audit.** `agent/audit.py`: use the key id as the actor for managed keys (tier name for env keys). Write rows for create, revoke, delete, rotate, and for a denied use of a known managed key (revoked, rotated out, rate limited). Unknown-key 401s are logged to the app log without the value, not as audit rows, so an anonymous caller cannot fill the audit table (decision for approval).
7. **Config.** `agent/config.py`: `DEFAULT_RATE_PER_MIN = 120`, `MAX_RATE_PER_MIN = 6000`, `MAX_OVERLAP_MINUTES = 1440`.
8. **Docs.** Describe the key API, tiers, break-glass and rate limit in `docs/AGENT.md`; tick A3 in `docs/ACCESS-ALIGNMENT_v001.md`; update `.claude/memory.md`.
9. **Version.** `agent/__init__.py` 0.3.3 to 0.4.0 (new routes, minor). UI unchanged.

## Test cases
All run on the in-memory SQLite fallback (`AGENT_DB_PATH=":memory:"`); no live services. File: `agent/tests/test_client_keys.py` unless noted.
| Test | Step | Behaviour | Failure path |
|---|---|---|---|
| test_migration_creates_table_idempotent | 1 | table exists after two runs | n/a |
| test_create_returns_value_once_stores_hash | 2 | value returned, row has hash and last4 only | list never returns value |
| test_revoke_idempotent | 2 | status revoked, second call ok | unknown id 404 |
| test_delete_only_when_revoked | 2 | delete revoked ok | active key refused (409, acceptance 6) |
| test_rotate_sets_rotating_with_overlap | 2 | new key active, old rotating | overlap above 1440 refused |
| test_bucket_burst_then_429 | 3 | burst allowed, then refused with retry_after | another key unaffected |
| test_bucket_refills_with_clock | 3 | tokens return after time | n/a |
| test_managed_read_reads_403_on_admin | 4 | acceptance 2 | read key on admin route 403 |
| test_managed_admin_succeeds | 4 | acceptance 3 | unknown key 401; missing key 401 |
| test_revoked_key_401_everywhere | 4 | acceptance 4 | WS frame with revoked key closes 4401 |
| test_rotating_until_revoke_at | 4 | works before revoke_at | 401 after, with fake clock |
| test_rate_limited_returns_429 | 4 | 429 with Retry-After | env keys not limited |
| test_env_keys_still_work | 4 | acceptance 7 | start refused if keys equal (existing) |
| test_ws_managed_key_either_tier | 4 | `test_ws_auth.py` acceptance 10 | unknown key 4401 |
| test_list_no_value_no_hash | 5 | acceptance 9 | n/a |
| test_admin_routes_require_admin | 5 | managed read cannot create | 403 |
| test_audit_rows_no_secret | 6 | acceptance 8 | scan table for value |
| test_bug928_header_path_still_works | 4 | proxy `X-API-Key` on WS upgrade still accepted | regression guard |

## Data, API and config changes
- Table `agent_client_keys` (step 1).
- New endpoints under `/api/keys` (step 5). Admin tier only.
- New constants in `config.py` (step 7). No new env vars.

## Versioning
- Bump: minor, agent 0.3.3 to 0.4.0. Component: API (agent). UI: no change.
- Files: `agent/__init__.py`, and `agent/tests` report files under `docs/test-reports/` as in the 0.3.3 release.
- Tag: `api-v0.4.0`.

## Documentation to update (Document stage)
- `docs/AGENT.md`, `docs/ACCESS-ALIGNMENT_v001.md`, `.claude/memory.md`.
- EA artefacts: skipped (no architecture change; the agent's component diagram is unchanged).

## Estimate and priority
Estimate 5, priority high (access alignment A3, blocks managed console keys in [504]).

## Risks and rollback
- Conflict with bug-928 in `auth.py` (mitigated by sequencing and the header-path test).
- In-process limiter resets on restart (accepted in scope Q2).
- Rollback: revert the commit, or redeploy `api-v0.3.3`. The table is additive and can stay; old code ignores it.
