---
artefact: validate
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 1
status: final
based_on: [deploy-v1.md]
---

# Validate: [510] Pi-Hub agent client API key management

Live on `pi-hub.local`, agent 0.4.0, checked from inside the agent container. Statuses only; no key value was printed or stored.

| Check | Expected | Got |
|---|---|---|
| Create through console (`POST /agent/api/keys`) | 201, value once | 201, value returned, last4 only |
| List (admin) | no value or hash | 200, no `value` or `key_hash` field |
| Managed read key, `GET /api/containers` | 200 | 200 |
| Managed read key, `POST …/start` | 403 | 403 |
| Managed read key, `GET /api/keys` | 403 | 403 |
| Delete while active | 409 | 409 |
| Revoke | 200 | 200 |
| Revoked key, `GET /api/containers` | 401 | 401 |
| Delete after revoke | 204 | 204 |
| Environment read key | 200 | 200 |
| Audit rows | create, revoke, delete, denied (revoked, tier) | 9 key rows; no value in any |

Both test keys were revoked and deleted. None remain on the Pi.

**Not checked live:** the rate limit (429) and rotation with overlap on the Pi. Both are covered by tests, not run against the Pi. A browser check of the Keys screen is not in this item (no UI change).

**Result:** pass.
