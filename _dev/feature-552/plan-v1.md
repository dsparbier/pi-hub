---
artefact: plan
item: feature-552
ref: "[552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["scope-v2.md"]
created: 2026-12-15T04:18:17Z
agent: claude-code
device: ubuntu-wsl
---

# Plan: [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest

## Stubs
One stub. The real Pi-Hub ingest, [544], is planned and not built.

| Stub | Dependency | Provider | Status | Contract | Why the real thing cannot be used now |
|---|---|---|---|---|---|
| STUB-1 | Pi-Hub log ingest: WebSocket, first-frame token, frame format | pi-hub, [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams | pending | DEV-Hub description of [544] (frame format, first-frame token) and DR-0056, the provider's documented interface | [544] is not built, so there is no endpoint to connect to |

- **What it stands in for:** the ingest's WebSocket accept, first-frame token check and frame parsing. The agent's side is real: it opens the socket, sends `{"token": ...}` first, then sends records in the stated frame format.
- **What it cannot prove:** that a real ingest accepts these frames, that the token check passes against a live token, and the throughput of a real stream. The real-ingest integration test is skipped by default, so these stay unproven until [544] ships.
- **How it is removed:** when [544] is delivered and its endpoint is up, run the integration test against it with streaming enabled (`PI_HUB_LOG_URL` set). Then delete the fake ingest from the test fixtures and point the integration test at the real endpoint. Enabling item: [544].
- **Items to file (Build, after approval):** a `technical-debt` item on pi-hub, "Replace the fake Pi-Hub ingest in the streaming tests with the real [544] endpoint", linked to [544] with `stubs`. A `dependency` item for [544] already exists; no provider item is needed beyond it.
- **Recorded:** `$DC stub <dir> record --id STUB-1 ... --status proposed` (below).

## Approach
Replace the DEV-Hub target in `agent/dev_hub_stream.py` with the Pi-Hub ingest. The client connects to `PI_HUB_LOG_URL`, sends `{"token": PI_HUB_LOG_TOKEN}` as the first frame, then streams records. The token is read from the environment at connect time. It is never stored in the metrics DB, never placed in a URL, and never returned by the API.

Rejected alternatives:
- *Keep the DEV-Hub target and add a Pi-Hub target alongside it.* Two receivers for one agent. DR-0053 retires DEV-Hub's receiver, so this would keep a dead path alive.
- *Store the token in the DB meta table, as the current settings do.* Puts a secret at rest in SQL-Hub. Rejected by Q3 (env only).
- *Self-provision the token from the ingest.* Needs an admin credential and an endpoint [544] does not describe (Q3 option b).

## Steps
Each step is built and tested before the next.

1. **Config.** `agent/config.py`: add `pi_hub_log_url` (from `PI_HUB_LOG_URL`, default empty) and `pi_hub_log_token` (from `PI_HUB_LOG_TOKEN`, default empty). Done when `Config()` reads both from the environment, and a test sets and clears them.
2. **Settings.** `agent/dev_hub_settings.py`: remove `dev_hub_url` and `dev_hub_api_key` from the overridable keys (`_KEYS`), and keep `enabled` and `level`. Read the ingest URL from `cfg.pi_hub_log_url`. Done when `get_all()` returns no token and `update()` refuses `dev_hub_api_key` as an unknown setting.
3. **Routes.** `agent/routes_dev_hub_stream.py`: `StreamingSettingsUpdate` drops `dev_hub_url` and `dev_hub_api_key`. Its `status()` reports `enabled`, `level`, `connected`, `last_error`, and `reason` (for example "PI_HUB_LOG_TOKEN not set"). The route names stay, so the console's status panel still loads. Done when a PUT with a token field returns 422 and status reports the reason.
4. **Client.** `agent/dev_hub_stream.py`:
   - Replace `_get_or_create_token`, `_invalidate_token` and the `/api/log-sources` calls with a single `_ingest_url()` that returns `PI_HUB_LOG_URL` as a `ws://` or `wss://` URL with no query string.
   - In `_stream_loop`, after `websockets.connect(...)`, send `{"token": token}` as the first frame, then send queued records. A close with code 1008, or an HTTP 401 or 403 at handshake, is a rejected token: log it, stop the loop, and set `last_error`. Do not retry with the same token. Other errors keep the existing backoff.
   - Add `"source": "pi-hub-agent"` to each entry built in `DevHubStreamHandler.emit`.
   - Done when the fake-ingest tests pass (step 6).
5. **Start rule.** `start()` does nothing, and sets `last_error` to "PI_HUB_LOG_TOKEN not set", when the token or URL is empty. Done when a test with no token opens no connection.
6. **Tests.** New `agent/tests/test_dev_hub_stream.py`:
   - A fake ingest (a local `websockets` server on an ephemeral port) that records the first frame and the records.
   - Tests: first frame is the token, and the URL has no token (criterion 1 and 5); each record has `source` (criterion 2); a rejected token closes and sends no records (criterion 3); streaming off opens no connection (criterion 4); a PUT with a token field is refused (criterion 5); no request to `/api/log-sources` (criterion 6, using a fake HTTP route that fails the test if hit); missing token reports a reason (criterion 7).
   - Failure paths: unreachable ingest (backoff, no crash), malformed frame from the ingest (ignored), oversize message (truncated to 10 000 characters, as today).
   - One integration test, `@pytest.mark.integration`, that connects to `PI_HUB_LOG_URL` if set and is skipped by default (criterion 1, live half).
   - No test uses a live service. The integration test is marked and skipped unless `-m integration` is given.
7. **Compose and env.** `docker-compose.yml`: remove `DEV_HUB_URL`, `DEV_HUB_API_KEY` and `DEV_HUB_LOG_STREAMING_ENABLED` from the agent service; add `PI_HUB_LOG_URL=${PI_HUB_LOG_URL:-}` and `PI_HUB_LOG_TOKEN=${PI_HUB_LOG_TOKEN:-}`. `.env.example`: the same two keys, with a comment that the token is set by hand per host and not committed. Done when `docker compose config` parses and shows the new keys.
8. **Docs.** `docs/AGENT.md`: the streaming section gets the target, the first frame, the source tag and the env variables. Done when the section matches steps 1 to 5.
9. **Version.** `agent/__init__.py`: `__version__` from `0.4.0` to `0.5.0` (minor: new behaviour and a changed config surface). The api version is unchanged, as this change does not change the API's shape beyond removing two settings fields. Confirm the `/health` output shows `0.5.0` in the test that already covers it.
10. **Gate.** Run the agent suite (`cd agent && python -m pytest`). Expected: all existing tests pass, plus the new tests, with the integration test skipped.

## Test cases
| Test | Covers | Behaviour | Failure path |
|---|---|---|---|
| `test_config_reads_pi_hub_log_env` | step 1 | both values read from env, empty by default | n/a |
| `test_settings_refuses_token_field` | step 2, criterion 5 | `update({"dev_hub_api_key": ...})` raises ValueError | the refusal is the failure path |
| `test_status_reports_missing_token` | step 3, criterion 7 | status has `reason` "PI_HUB_LOG_TOKEN not set" | n/a |
| `test_put_with_token_field_is_422` | step 3, criterion 5 | PUT returns 422 | the 422 is the failure path |
| `test_first_frame_is_token_url_has_no_token` | step 4, criterion 1 | fake ingest sees the token as first frame; URL has no `token` | fake ingest closes on a wrong token, test asserts it |
| `test_records_carry_source_tag` | step 4, criterion 2 | each record has `source: "pi-hub-agent"` | a record without the tag fails the test |
| `test_rejected_token_stops_and_sends_nothing` | step 4, criterion 3 | close 1008 sets `last_error`, no record sent | this is the failure path |
| `test_streaming_off_opens_no_connection` | step 4, criterion 4 | no connect when `enabled` is false | n/a |
| `test_no_log_sources_call` | step 4, criterion 6 | fake HTTP route to `/api/log-sources` is never hit | a hit fails the test |
| `test_missing_token_opens_no_connection` | step 5, criterion 7 | `start()` sets reason, no socket | this is the failure path |
| `test_unreachable_ingest_backs_off` | step 4 failure path | connect error retried, no crash | n/a |
| `test_malformed_ingest_frame_ignored` | step 4 failure path | bad frame from ingest does not stop the stream | n/a |
| `test_integration_real_ingest` (integration) | criterion 1, live half | sends to `PI_HUB_LOG_URL` when set | skipped by default |

## Data, API and config changes
- **Config:** `PI_HUB_LOG_URL` and `PI_HUB_LOG_TOKEN` added. `DEV_HUB_URL`, `DEV_HUB_API_KEY` and `DEV_HUB_LOG_STREAMING_ENABLED` removed from the agent's environment.
- **API:** `PUT /dev-hub-stream/settings` loses `dev_hub_url` and `dev_hub_api_key`. Callers that send them are refused (422). The console does not send them; this was checked in the scope's As-is section. `GET /dev-hub-stream/status` gains `reason`.
- **DB:** the `dev_hub_stream_settings` meta value keeps `enabled` and `level`. Stored `dev_hub_url` and `dev_hub_api_key` values are ignored and not read. They are not deleted in this release. A follow-up can remove them.
- **Schema:** none.

## Versioning
- Bump: minor. Agent `0.4.0` to `0.5.0`.
- Component: agent only (the agent's own version). The UI is not changed. Check the UI, which shows the agent version, for a hard-coded `0.4.0` at Build.
- Files that carry the version: `agent/__init__.py` (`__version__`). Any other agent version string found at Build is updated in the same commit.
- Tag: `pi-hub-agent-v0.5.0` on the release commit, if the fleet tag rule names the agent tag. Confirm at Package.

## Documentation to update (Document stage)
- `docs/AGENT.md`: streaming section (step 8).
- `docs/Project-Tracker.md`: a dated line for the change.
- EA artefacts: skipped. No architecture change beyond the existing decisions DR-0053 and DR-0056.

## Estimate and priority
- Estimate: 3 (the client rewrite is small; the tests carry most of the work).
- Priority: medium. [544] is not built, so delivery is blocked on it, but the client change should be ready for it.

## Risks and rollback
- **Streaming enabled before [544] is live** sends to nothing. Mitigation: off by default, and the status shows the reason.
- **Token spread across many containers** (Q3 note). Each host's `.env` must be set by hand, and rotation is a manual edit on each host. Mitigation: env only, never logged. A per-container rollout and per-source tokens are a separate decision, to be filed before the rollout.
- **Settings compatibility.** A removed field returns 422. The console does not send it. The check is in the tests.
- **Rollback:** revert the commit and redeploy the previous agent tag (`0.4.0`). The old DEV-Hub target returns, and `DEV_HUB_*` env values are restored from the previous `.env`.

## Open questions for the plan
None.
