---
artefact: verify
item: feature-552
ref: "[552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["build-v1.md"]
created: 2026-12-15T04:29:27Z
agent: claude-code
device: ubuntu-wsl
---

# Verify: [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest

## Test gate
- Command: `~/.claude/scripts/pytest-gate.sh agent 0.5.0`
- Run mode: the gate planned a full run (major-version rule for 0.5.0 per the plan output). Full suite run.
- Result: PASSED. 97 passed, 1 skipped (the live-ingest integration test, skipped because `PI_HUB_LOG_URL` is not set).
- Report: `agent/test-reports/pytest-0.5.0.txt` (not committed; gate output).
- Environment: dev (WSL, Python 3.13 in the agent venv).

## Planned test cases
Every case in plan-v1 ran and passed, except the integration case, which is skipped by design:
- `test_first_frame_is_token_and_url_has_no_token`: pass
- `test_records_carry_source_tag`: pass
- `test_rejected_token_stops_and_sends_nothing`: pass
- `test_streaming_off_opens_no_connection`: pass
- `test_missing_token_opens_no_connection`: pass
- `test_no_request_to_devhub_log_sources`: pass
- `test_settings_refuses_token_and_url_fields`: pass
- `test_put_with_token_field_is_422`: pass
- `test_unreachable_ingest_keeps_running_and_reports`: pass
- `test_oversize_message_is_truncated`: pass
- `test_real_ingest_accepts_records` (integration): skipped by default
- `test_config_reads_pi_hub_log_env` (plan step 1): covered in the streaming tests by the fixtures that set and clear both values. No separate test was written, so this row is a gap. See findings.
- `test_status_reports_missing_token` and `test_status_never_returns_the_token`: pass
- Added in review: `test_redact_blanks_secret_names_and_keeps_others`, `test_redact_leaves_input_unchanged_and_tolerates_missing_config`, `test_inspect_route_never_returns_the_log_token`, `test_level_must_be_a_real_level`, `test_stale_devhub_values_are_dropped_not_written_back`: pass

## Acceptance criteria
1. Records go to the ingest with the token in the first frame, not the URL. Evidence: `test_first_frame_is_token_and_url_has_no_token`. The live half is the integration test, skipped (not yet live).
2. Every record carries `source: "pi-hub-agent"`. Evidence: `test_records_carry_source_tag`.
3. A rejected token closes the stream, and nothing is sent before the first frame. Evidence: `test_rejected_token_stops_and_sends_nothing`.
4. Streaming is off by default; no connection when off. Evidence: `test_streaming_off_opens_no_connection`.
5. Target and token changes go through the settings route, and the token is never accepted, stored or returned. Evidence: `test_settings_refuses_token_and_url_fields`, `test_put_with_token_field_is_422`, `test_status_never_returns_the_token`, `test_inspect_route_never_returns_the_log_token`, `test_stale_devhub_values_are_dropped_not_written_back`. Restart on change: `apply_live_settings` (exercised by the streaming-off test; no dedicated restart test, see findings).
6. No call to DEV-Hub `/api/log-sources`. Evidence: `test_no_request_to_devhub_log_sources` (a static check on the module source).
7. No token means no streaming, with a reason. Evidence: `test_missing_token_opens_no_connection`.

## Stub check
`python3 ~/.claude/skills/dev-cycle/scripts/devcycle.py stubs _dev/feature-552` returns ok: true, no problems. STUB-1 marker is in `agent/tests/test_dev_hub_stream.py`; the guard is `agent/stubs.py`, tested by `agent/tests/test_stubs_guard.py`.

## Code review
Review run at medium level over the uncommitted changes. Findings and outcome:
1. **Important: token readable through the container inspect route.** `GET /api/containers/{id}` returned `Config.Env` unredacted to any read-key holder, so `PI_HUB_LOG_TOKEN` would leak. Fixed: `redact_container_env` in `agent/routes_containers_ro.py` blanks values of secret-named variables (KEY, TOKEN, SECRET, PASS). Test: `agent/tests/test_container_env_redaction.py`.
2. **Stale DEV-Hub values left in the DB.** `dev_hub_settings` kept `dev_hub_url` and `dev_hub_api_key` from the old version. Fixed: `_read` keeps only allowed keys, and writes drop the rest. Test: `test_stale_devhub_values_are_dropped_not_written_back`.
3. **Records can be lost on disconnect.** Nit. Fixed in the docs: delivery is best effort, with no retry queue (`docs/AGENT.md`).
4. **`/logs/streaming/status` read the removed env var.** Nit. Fixed: the route now reads the stream status only, and its docstring is updated (`agent/routes_host.py`).
5. **`config.py` section header.** Nit. Fixed: the stats settings sit under the original block.
6. **Bare DEV-Hub ids in docs and code comments.** Nit. Fixed: full `[id] Name` titles in `docs/AGENT.md`, `agent/dev_hub_stream.py` and the test file.
7. **Level accepted any string.** Nit. Fixed: the route returns 422 unless the level is DEBUG, INFO, WARNING, ERROR or CRITICAL. Test: `test_level_must_be_a_real_level`.

## Gaps found in this verify (not blocking, recorded)
- The plan's test `test_config_reads_pi_hub_log_env` was not written as its own test. The behaviour is covered indirectly. Recommend a direct test in Document or the next release.
- No dedicated test that a change through the settings route restarts a running stream at once. The code path is `apply_live_settings`, which stops and restarts. Recommend adding it.
- Review finding 3 (records lost on disconnect) was accepted as best effort, not fixed. A retry queue is a design change, so it would go back to Plan if wanted.

## Outcome
PASS. Gate passed, planned tests pass (integration skipped by design), acceptance criteria have evidence, the review's important finding is fixed with a test. The test result is recorded in DEV-Hub (`pytest-gate`, environment dev), and the test files are linked as refs.
