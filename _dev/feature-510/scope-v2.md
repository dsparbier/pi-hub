---
artefact: scope
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 2
status: final
supersedes: scope-v1.md
based_on: [scope-v1.md]
created: 2026-12-14T18:20:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [510] Pi-Hub agent client API key management

## Problem or goal
pi-hub-agent accepts two fixed keys from the environment: `AGENT_READ_KEY` and `AGENT_ADMIN_KEY`. Every caller shares them, none can be revoked alone, and none has its own limit. FLEET-ACCESS-STANDARD §1, §2 and §4 require managed client keys: each key has a name, a tier, a rate limit and a status; the value is shown once and only its hash is stored; a key is revoked before it is deleted; and keys can be rotated. This item adds managed keys to pi-hub-agent. It is part of the access alignment (A3, docs/ACCESS-ALIGNMENT_v001.md).

Answers (dashboard, 2026-12-14, all recommended):
- Q1 tiers: two tiers, read and admin. The environment admin key stays as break-glass.
- Q2 rate limit: a per-key in-process token bucket in the agent.
- Q3 expiry: not now; revoke and rotate only.
- Q4 UI: API only here. The key list in the console is part of [504].

## Current state (as-is)
- `agent/auth.py`: `verify_key(api_key, admin)` compares against `cfg.admin_key` and `cfg.read_key` with `secrets.compare_digest`. `require_read` and `require_admin` are FastAPI dependencies on `APIKeyHeader("X-API-Key")`. `ws_authenticate(ws, admin)` reads the first frame `{"type":"auth","key":...}` (timeout `cfg.ws_auth_timeout_s`) and closes with 4401 on failure. There is no key store and no rate limiter.
- `agent/config.py:37-38`: `read_key` and `admin_key` come from `AGENT_READ_KEY` and `AGENT_ADMIN_KEY`. `agent/app.py` lifespan refuses to start unless both are set and differ.
- Route tiers: `require_admin` on container control (`routes_containers_ctl.py`), image pull and prune (`routes_images.py`), and DEV-Hub stream settings (`routes_dev_hub_stream.py:32`). `require_read` on read routes (`routes_containers_ro.py`, `routes_images.py`, `routes_host.py`, `routes_dev_hub_stream.py:19`). WebSockets: `routes_containers_ro.py:154,176` (`admin=False`), `routes_exec.py:38` and `routes_tasks.py:22` (`admin=True`).
- `agent/audit.py`: `record()` writes audit rows with an actor string. Today the actor is the tier name, so it cannot tell two read callers apart.
- Storage: `agent/db.py` `open_database(cfg)` returns the SQL-Hub database when `SQL_HUB_URL` is set (production), otherwise the local SQLite fallback (tests). `agent/sql_hub_client.py` provides `query_read` and `query_write`.
- The agent publishes no port. Its only ingress is the console nginx.

## In scope
1. **Key store.** A table `agent_client_keys` in the agent's database: `id`, `name`, `tier` (`read` | `admin`), `key_hash` (SHA-256 of the key), `last4`, `rate_per_min`, `status` (`active` | `rotating` | `revoked`), `created_at`, `revoke_at`, `revoked_at`, `last_used_at`. The key value is never stored. It is returned once, at creation or rotation.
2. **Verification.** `verify_key` and `ws_authenticate` accept either an environment key (unchanged, break-glass for admin, and the console's read key from bug-928) or an active managed key whose hash matches. A managed key with the tier `read` cannot reach an admin route (403, as today). A `rotating` key stays valid until its `revoke_at`. A revoked key gets 401.
3. **Rate limit.** A per-key token bucket in the agent process, sized by `rate_per_min` (default 120, max 6000). Over the limit: HTTP 429 with `Retry-After`. The limit applies to REST requests and to WebSocket opens, not to each message. Environment keys are not limited, so the console and break-glass are never locked out by a limit.
4. **Admin API** (admin tier only, environment admin key or a managed admin key):
   - `POST /api/keys` body `{name, tier, rate_per_min}`: creates a key and returns its value once.
   - `GET /api/keys`: lists keys with `id`, `name`, `tier`, `last4`, `status`, `rate_per_min`, `created_at`, `last_used_at`. Never the value.
   - `POST /api/keys/{id}/revoke`: sets `status=revoked`. Idempotent.
   - `DELETE /api/keys/{id}`: allowed only when `status=revoked`. Returns 409 otherwise.
   - `POST /api/keys/{id}/rotate` body `{overlap_minutes}` (default 60, max 1440): creates a new key with the same name, tier and limit, and sets the old key to `rotating` with `revoke_at = now + overlap`. Returns the new value once.
5. **Audit.** Every key action writes an audit row: create, revoke, delete, rotate, and each denied use (401 or 403). The row carries the key `id` and `last4`, never the value. Authenticated requests carry the key `id` as the actor, not only the tier.
6. **Environment keys are kept.** `AGENT_READ_KEY` and `AGENT_ADMIN_KEY` remain required at start, and the lifespan check is unchanged.
7. **Tests.** Listed under acceptance criteria. No live services: the store runs on the in-memory SQLite fallback.

## Out of scope
- Expiry dates (Q3, not now).
- The key list in the console and the Settings > Access panel: [504] Console connection panel in Settings > Access (Mode A / Mode B).
- Console proxy and browser auth: [928] Pi-Hub console ships default agent keys in the browser bundle (in progress: `_dev/bug-928`). This item does not change nginx or the console client.
- Rotating the environment keys (D7, deferred to the TLS work).
- Limits on other fleet services' keys: [607] and each service's own item.
- Per-message WebSocket limits.

## Acceptance criteria
1. A managed key is created through `POST /api/keys`. Its value is returned once, and the stored row holds only the SHA-256 hash and `last4` (test: the row has no value; a second `GET` does not return it).
2. A managed read key reads `GET /api/containers` (200) and is refused on `POST /api/containers/{cid}/start` (403) (test).
3. A managed admin key succeeds on an admin route (test). An unknown key gets 401 (test). A missing key gets 401 (existing behaviour, kept).
4. A revoked key gets 401 on every route, including the WebSocket auth frame (test). A `rotating` key works until `revoke_at` and then gets 401 (test, with an injected clock).
5. The `rate_per_min` bucket allows the configured burst, then returns 429 with `Retry-After` for the same key. A second key is not affected (test).
6. `DELETE /api/keys/{id}` returns 409 for an active key and 204 for a revoked one (test).
7. The environment keys still authenticate, and are not rate limited (test). Start-up still refuses unless both are set and differ (existing test, kept).
8. Audit rows exist for create, revoke, delete, rotate and each denied use, and none contains a key value (test scanning the audit table).
9. `GET /api/keys` returns no key value and no hash (test).
10. The WebSocket first-frame auth accepts a managed key of either tier, and closes with 4401 for an unknown one (test in `agent/tests/test_ws_auth.py`).

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Key store | `agent/db.py` (migration), `agent/client_keys.py` (new) | Table, hash, create, list, revoke, delete, rotate. |
| Auth | `agent/auth.py` | `verify_key` and `ws_authenticate` also check managed keys; rate-limit dependency. |
| Rate limit | `agent/rate_limit.py` (new) | Per-key token bucket. |
| Routes | `agent/routes_keys.py` (new), `agent/app.py` (router include) | Admin key endpoints. |
| Audit | `agent/audit.py` | Key id as actor; key action rows. |
| Config | `agent/config.py` | Default and maximum limit constants. |
| Tests | `agent/tests/test_client_keys.py` (new), `agent/tests/test_auth.py`, `test_ws_auth.py`, `test_ws_admin_auth.py` | Acceptance 1 to 10. |
| Docs | `docs/AGENT.md`, `docs/ACCESS-ALIGNMENT_v001.md`, `.claude/memory.md` | Key API, tiers, break-glass, rate limit. |

## Dependencies
| Dependency | Status | Contract | Provider | Needed for | Action |
|---|---|---|---|---|---|
| Agent database (SQL-Hub or local SQLite) | available | `agent/db.py` `open_database` | pi-hub | Key table | use |
| Agent WebSocket and HTTP auth | available | `agent/auth.py` | pi-hub | Extended verification | use |
| bug-928 key fix (console proxy, header-based WebSocket auth) | pending | `_dev/bug-928/scope-v2.md` | pi-hub | bug-928 changes `ws_authenticate` and the verification entry point too | sequence: Plan must order the two changes so neither overwrites the other (see Risks) |
| FLEET-ACCESS-STANDARD §1, §2, §4, §7 | available | `~/projects/_fleet/FLEET-ACCESS-STANDARD.md` | fleet | Key rules and tests | use |

## Constraints and fleet rules that apply
- FLEET-ACCESS-STANDARD §2 (masked, shown once, hash only, revoke before delete, never in a URL or log), §4 (create, use, rotate, revoke), §7 (tests).
- Keys are not written to the repository, the image or the logs. The central secrets file is not touched.
- HTTP only between containers. The WebSocket auth stays first-frame, with the proxy header added by bug-928.
- Data goes to the agent's database, which is SQL-Hub in production (fleet default).
- Changes stay in `~/projects/pi-hub`.

## Risks
- **Conflict with bug-928 on `auth.py`.** Both items change `verify_key` and `ws_authenticate`. Effect: a bad merge drops the proxy header or the managed-key check. Mitigation: Plan sequences bug-928 Build first, then this item builds on it, with one test covering both paths.
- **In-process rate limit resets on restart and is per container.** Effect: a key can exceed its limit across a restart. Accepted by Q2.
- **Lost admin key.** Effect: no managed admin can be created. Mitigation: the environment admin key stays as break-glass (Q1).
- **Hash-only storage.** A lost key cannot be recovered; it must be rotated. Accepted by the standard (shown once).
- **Revocation latency.** A key in the database is checked per request, so revocation is immediate. No cache is used.

## Questions
None. Q1 to Q4 were answered on the dashboard (see Answers above).

## Fast path
not eligible: new table, new endpoints, a new auth path and a new rate limit. Schema and public API change.
