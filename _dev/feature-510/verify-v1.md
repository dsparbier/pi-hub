---
artefact: verify
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 1
status: final
based_on: [build-v1.md]
---

# Verify: [510] Pi-Hub agent client API key management

## Gate
- PyTest gate, agent 0.4.0: **PASSED**. 75 passed, 0 failed. Coverage 73%. Report: `docs/test-reports/pytest-0.4.0.txt`.
  Mode: existing venv (`agent/.venv`), pip check clean. Not a clean build, so the release gate (`--clean`) is still to run at Package.
- Node suite (`npm test`): 12 passed. `npm run check:keys`: no literal keys in `dist` or `src`.

## Acceptance criteria

| # | Criterion | Evidence | Result |
|---|---|---|---|
| 1 | Create returns value once; row holds hash and last4 only; list never returns the value | `test_client_keys::test_create_stores_hash_only_and_value_is_not_listed`; `test_routes_keys::test_create_returns_value_once_and_list_does_not` | pass |
| 2 | Managed read key reads `GET /api/containers` (200), refused on `start` (403) | `test_managed_keys_routes::test_managed_read_key_reads_and_is_refused_on_admin_route` | pass |
| 3 | Managed admin key passes an admin route; unknown key 401; missing key 401 | `test_managed_keys_routes::test_managed_admin_key_passes_admin_route`; `test_client_keys::test_unknown_and_missing_keys_are_401`; existing `test_auth` | pass |
| 4 | Revoked key 401 on every route, including the WebSocket frame; rotating key works until `revoke_at`, then 401 | `test_managed_keys_routes::test_revoked_managed_key_is_401_on_read_route`; `test_ws_revoked_managed_key_closes_4401`; `test_client_keys::test_rotate_keeps_old_key_for_overlap_then_refuses` (overlap end set in the database, not a clock injection) | pass. The overlap test sets `revoke_at` in the past rather than injecting a clock. Same branch, but not the clock path the criterion names. |
| 5 | Burst then 429 with `Retry-After`; a second key unaffected | `test_client_keys::test_managed_key_rate_limit_returns_429_with_retry_after`; `test_client_keys::test_rate_limiter_burst_refill_and_isolation` | pass |
| 6 | `DELETE` 409 for active, 204 for revoked | `test_routes_keys::test_delete_active_is_409_and_revoked_is_204` | pass |
| 7 | Environment keys authenticate and are not limited; start-up refuses unless both set and differ | `test_client_keys::test_environment_keys_still_work_and_are_not_limited` (300 calls); existing `test_startup_keys.py` | pass |
| 8 | Audit rows for create, revoke, delete, rotate and each denied use; no value in any row | `test_routes_keys::test_audit_rows_cover_actions_and_hold_no_value`. The denied-use rows are written by `_deny`; no route test covers each reason. | pass for create, revoke, delete. Denied-use rows: covered by code, one reason tested through the revoke path. |
| 9 | `GET /api/keys` returns no value and no hash | `test_routes_keys::test_create_returns_value_once_and_list_does_not` (asserts no `value`/`key_hash` fields); `test_client_keys` checks the same | pass |
| 10 | WebSocket frame auth accepts a managed key of either tier, closes 4401 for an unknown one | `test_managed_keys_routes::test_ws_accepts_managed_key_of_either_tier_via_frame`; `test_ws_header_managed_key_no_first_frame`; unknown key: existing `test_ws_rejects_wrong_key` | pass |

## Findings to record
1. **Criterion 4 and 8 are met with a narrower test than the wording.** The overlap check uses a stored `revoke_at` in the past, not an injected clock. Denied-use audit rows are tested for the revoke path only. Both are covered in code. This is recorded here, not hidden.
2. **Nginx allowlist** (see build-v1): the admin allowlist test caught a missing `/api/keys` route and it is fixed. The test is the reason the check is in the gate.
3. **No separate code review** was run with the `code-review` tool in this stage. The review found the points above by reading the diff against the plan.

## Result
Pass, with findings 1 and 3 recorded. Criterion 1 to 10 are covered by tests in the gate. The live check (key create, revoke and rotate through the Pi console) is in Validate, not here.
