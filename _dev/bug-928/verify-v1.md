---
artefact: verify
item: bug-928
ref: "[928] Pi-Hub console ships default agent keys in the browser bundle"
project: pi-hub
version: 1
status: final
based_on: [build-v1.md]
---

# Verify: [928] Pi-Hub console ships default agent keys in the browser bundle

## Test gate
| Suite | Command | Result |
|---|---|---|
| Agent (pytest, project venv) | `cd agent && .venv/bin/python -m pytest -q` | 49 passed |
| Console (Node test runner) | `npm test` | 12 passed |
| Console build | `npx vite build` | succeeds |
| Bundle and source key scan | `node scripts/check-no-key.mjs dist src` | no literal keys |
| Tracked-file key scan | `git ls-files` excluding `_dev/`, scanned | no literal keys |
| Console image build (runs the scan in its build stage) | `docker build -t pi-hub-console:verify .` | builds |
| Nginx config inside the image | `nginx -t` in the running container | successful |

No live service was used by any test. The container checks used an echo server on a Docker network as the upstream.

## Acceptance criteria
| # | Criterion | Evidence | Result |
|---|---|---|---|
| 1 | Built bundle has no literal agent or service key | `check-no-key dist` in the image build; `dist` scanned | met |
| 2 | Browser sends no `X-API-Key` for `/agent/` or service paths | `grep X-API-Key src` is empty; `tests/fleet-config.test.mjs`; the served page has no key values (checked) | met |
| 3 | nginx adds the read key to `/agent/`, and the admin key only on the admin allowlist | `agent/tests/test_nginx_admin_allowlist.py` (both directions); rendered config checked | met (regex checked against routes, not against a live agent) |
| 4 | WebSocket through `/agent/` authenticates from the header; first frame still works; neither closes 4401 | `test_ws_auth.py` (2 new header tests; existing first-frame and bad-frame tests pass) | met |
| 5 | Console refuses to start with a missing key, and names it | Container run with `AGENT_READ_KEY` and `AGENT_ADMIN_KEY` only: exit 1, names 13 variables, prints no value | met |
| 6 | Agent refuses to start unless both keys are set and differ | `agent/tests/test_startup_keys.py` (2 tests; this test did not exist before this verify and was added here) | met |
| 7 | A rejected key shows "Key rejected", with no key value | `src/fleet/agent/Containers.jsx` shows "Key rejected by pi-hub-agent" for HTTP 401 or 403. Checked by reading the code; not exercised in a browser | met in code; browser check not run |
| 8 | No key value in the repository or the image | Tracked files scanned (see above). `_dev/` excluded (see note). Two `docs/` files redacted. | met for the current tree |

## Plan test cases
All planned cases are present, except the note under criterion 7 (no browser test). The "run against old code" column in the build log was not run, and is not claimed here.

## Findings and fixes made during verify
- **Optional key not defined:** the console failed to start with `unknown "svc_ai_hub_key" variable` when that name was not in the environment. Fixed: the start-up check now requires `SVC_AI_HUB_KEY` to be defined, even if empty. Test added. Image rebuilt.
- **Keys in the tracked tree:** `docs/PLAN-monitoring-consolidation.md` (two lines) and `docs/READ-ME.dev-hub-logging.md` (one line) held the old literals. Redacted.
- **Test-only gap:** no test covered the start-up key check (criterion 6). Added.

## Notes and limits
- **Git history** still holds the old literal values. This verify covers the current tree only. The values are dev placeholders; rotation is deferred (D7).
- **`_dev/bug-928/scope-v1.md`** quotes the old literals. It is a superseded, immutable scope version, so it was not edited. Excluded from the tracked-file scan.
- **Container networking:** on this WSL host, containers cannot reach host ports (connection refused, including a plain container). Verify used a Docker network instead. The Pi's upstream route is not tested here. Validate will check it on the Pi.
- **Code review:** a self-review of the diff. The `/code-review` command was not run (user-triggered and billed).
- **Live-agent path:** `/agent/` routing to a running agent was not tested end to end here (the agent needs the Docker socket and SQL-Hub). Covered by pytest and the rendered config.

## Result
**pass.** All eight criteria are met for the current tree, with the limits above. The item goes to Package.
