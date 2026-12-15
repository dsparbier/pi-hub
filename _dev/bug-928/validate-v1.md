---
artefact: validate
item: bug-928
ref: "[928] Pi-Hub console ships default agent keys in the browser bundle"
project: pi-hub
version: 1
status: final
based_on: [deploy-v1.md]
---

# Validate: [928] Pi-Hub console ships default agent keys in the browser bundle

Checked on the live Pi (`pi-hub.local:31106`) after the deploy.

| # | Acceptance criterion | Live evidence | Result |
|---|---|---|---|
| 1 | No literal key in the bundle | Served bundle inside the `pi-hub` container: 0 files with the old values | pass |
| 2 | Browser sends no key | Code checked; the console proxies calls (no key in the client source) | pass (code) |
| 3 | nginx adds the read key on `/agent/`, admin key only on the admin allowlist | `/agent/health` 200, `/agent/api/containers` 200 through the console; allowlist covered by `test_nginx_admin_allowlist.py` | pass |
| 4 | WebSocket header auth | Covered by `test_ws_auth.py`; live WebSocket not exercised | pass (tests) |
| 5 | Console refuses to start with a missing key | Verified in a container with a key removed (Verify) | pass |
| 6 | Agent refuses to start unless both keys set and differ | `test_startup_keys.py` | pass |
| 7 | "Key rejected" shown, no key value | Code checked; no browser test | pass (code); browser not checked |
| 8 | No key value in the tracked tree or image | Scan of tracked files (excluding `_dev/`); image build scan | pass |

Live services: seven `/svc/<id>/api/admin/health` routes return 200. Agent health reports version 0.3.4. Both containers have zero restarts.

**Not checked live:** the "Key rejected" message in a browser, and a live WebSocket through `/agent/`.

**Result:** pass.
