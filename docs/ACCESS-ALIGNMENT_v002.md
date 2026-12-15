# Access Alignment v002: Pi-Hub

- **Repo:** `pi-hub`
- **Standard:** `_fleet/FLEET-ACCESS-STANDARD.md` v1.1 (2026-11-25)
- **Audit date:** 2026-11-25
- **DEV-Hub epic:** EPIC `pi-hub-Access Alignment` (DEV-Hub id 39)
- **Supersedes:** `ACCESS-ALIGNMENT_v001.md` (v001 is kept as the audit record).
- **Status:** A1 and A3 done. A2, A4 and the rest open.

## 1. Summary

The most serious finding in this batch. The console ships literal default agent keys in the browser bundle, and the admin key is sent from the browser. Agent auth is a fixed read and admin pair with no managed client keys.

## 2. Audit against the standard

| Standard | Requirement | Current state (evidence) | Status |
|---|---|---|---|
| §9.2 / §2 Secrets in browser | Admin key never in the browser | `src/config/fleet.js:28-29` has literal default values for the agent read and admin keys. `src/fleet/useAgent.js:52,96` sends the admin key from the browser. | Gap |
| §9.2 Browser overrides | No browser key overrides | `src/config/fleet.js:14-16` reads `keyOverrides` from localStorage `fleet.console.keys`. | Gap |
| §1 Client API key | Managed client keys | Fixed read and admin pair from config (`agent/auth.py`). No managed list. | Gap |
| §1 Platform keys | Held by the server | `agent/sql_hub_client.py:56` and `agent/dev_hub_stream.py:75` send keys from the server. | Aligned |
| §9.4 Console connection | Console connection in Settings > Access | None found. | Gap |
| §7 / §9.7 Tests | Key tests | `agent/tests/test_auth.py` exists. §9.7 cases not confirmed. | Partial |

## 3. Alignment plan

| Ref | DEV-Hub item | Type | Standard | Action |
|---|---|---|---|---|
| A1 | [928] Pi-Hub console ships default agent keys in the browser bundle | Bug | §9.2, §2 | Done: keys server-side only (UI 1.8.3, api 0.3.4, commit bd5244b). Rotation of the defaults deferred (D7). |
| A2 | [607] Pi-Hub console removes browser key overrides (fleet.console.keys) | Enhancement | §9.2 | Remove browser overrides. |
| A3 | [510] Pi-Hub agent client API key management | Feature | §1, §2, §4 | Done: managed client keys (api-v0.4.0, commit ca60016). Create, list, revoke, delete, rotate; hash-only storage; per-key rate limit; audit; environment keys kept as break-glass. |
| A4 | [504] Console connection panel in Settings > Access (Mode A / Mode B) | Feature | §9.4 | Console connection panel. Shared fleet item. |
| shared | [505] Shared apiClient and env.js runtime config helper for UIs | Feature | §9.5 | Use the shared client helper for all key reads and calls. Fleet epic item. |

Items are filed under the DEV-Hub epic above. Shared fleet items sit under the `fleet-Access Alignment` epic (DEV-Hub id 34).

## 4. Decisions needed

None.

## 5. Verification

- Confirm no key literal remains in the built bundle after A1.

---

Generated from the FLEET-ACCESS-STANDARD audit on 2026-11-25. If a DEV-Hub item changes type or moves, update its row here and keep the `[id] Name` form.
