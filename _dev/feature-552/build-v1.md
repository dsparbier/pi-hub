---
artefact: build
item: feature-552
ref: "[552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["plan-v1.md"]
created: 2026-12-15T04:24:55Z
agent: claude-code
device: ubuntu-wsl
---

# Build: [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest

Base commit: `8bdc9c1`. Code is not committed here; Package commits it.

## Steps done
| Step | Ready | Files changed | Notes |
|---|---|---|---|
| 1 Config | yes | `agent/config.py` | `pi_hub_log_url`, `pi_hub_log_token` from env. `Config` is frozen, so tests swap the streaming module's config (see tests). |
| 2 Settings | yes | `agent/dev_hub_settings.py` | Only `enabled` and `level` are overridable. A token or URL key raises ValueError. |
| 3 Routes | yes | `agent/routes_dev_hub_stream.py` | `extra="forbid"` on the PUT body, so a token field is 422. Status returns `reason`, `token_set`, `ingest_url`; never the token. |
| 4 Client | yes | `agent/dev_hub_stream.py` | Token in first frame; `_get_or_create_token` and `/api/log-sources` removed; `source` tag on each record; rejected token (1008, 4401, HTTP 401/403) stops the stream. Closure is detected on the socket, not only on send. |
| 5 Start rule | yes | `agent/dev_hub_stream.py` (`start`, `missing_reason`) | No connection when the URL or token is empty. |
| 6 Tests | yes | `agent/tests/test_dev_hub_stream.py` (new) | 11 pass, 1 integration test skipped (no `PI_HUB_LOG_URL`). |
| 7 Compose and env | yes | `docker-compose.yml`, `.env.example` | `docker compose --env-file .env.example config` exits 0. |
| 8 Docs | yes | `docs/AGENT.md` | New section "Central log streaming". |
| 9 Version | yes | `agent/__init__.py` | `0.4.0` to `0.5.0`. No other hard-coded agent version found in `src/`, `agent/`, `package.json`. |
| 10 Gate | yes | n/a | `cd agent && python -m pytest`: 92 passed, 1 skipped. Baseline before the change was 75 passed. |

## Tests written
| Test | Plan case | Result | Expected on old code (not run) |
|---|---|---|---|
| `test_first_frame_is_token_and_url_has_no_token` | criterion 1 | pass | yes (old code sends a URL token to DEV-Hub) |
| `test_records_carry_source_tag` | criterion 2 | pass | yes (no `source` field) |
| `test_rejected_token_stops_and_sends_nothing` | criterion 3 (failure path) | pass | yes |
| `test_streaming_off_opens_no_connection` | criterion 4 | pass | no (old code also reads an off flag) |
| `test_missing_token_opens_no_connection` | criterion 7 (failure path) | pass | yes |
| `test_status_never_returns_the_token` | criterion 5 (token never returned) | pass | yes |
| `test_no_request_to_devhub_log_sources` | criterion 6 | pass | yes |
| `test_settings_refuses_token_and_url_fields` | criterion 5 | pass | yes |
| `test_put_with_token_field_is_422` | criterion 5 | pass | yes |
| `test_unreachable_ingest_keeps_running_and_reports` | failure path | pass | n/a |
| `test_oversize_message_is_truncated` | failure path (carried over) | pass | no |
| `test_real_ingest_accepts_records` (integration) | criterion 1, live half | skipped | n/a |
| `test_stubs_guard.py` (template) | stub guard | pass | n/a |

The last column is my expectation only. I did not run these tests against the old code.

## Deviations from the plan
1. **Enabled flag variable renamed.** The plan said to remove `DEV_HUB_LOG_STREAMING_ENABLED`. The agent never set it in `docker-compose.yml`, so there was nothing to remove there. The default-from-env read in `dev_hub_settings.py` now reads `PI_HUB_LOG_STREAMING_ENABLED`, which is added to compose and `.env.example`. This is a naming choice, not a design change. No re-plan.
2. **Stub guard added.** The approved stub (STUB-1) is a test fixture only. Production code never uses a fake. The build gate still requires the marker and a `require_not_live()` call, so I copied the template to `agent/stubs.py` and added its test, and the fake ingest's `start()` calls `require_not_live("STUB-1")`.
3. **No separate `dependency` item.** The plan's step 4a lists a dependency item. [544] is already a DEV-Hub feature and is the enabling item, so I linked it directly: [544] blocks the debt item. No duplicate dependency item was filed.
4. **`stop()` waits 0.6 s.** Not in the plan. The queue worker thread is bounded to 0.5 s; waiting after cancel keeps the next stream from losing its first record to that thread. Also cancels the leftover ingest-wait tasks, which `asyncio.wait` does not cancel on its own.
5. **Accidental DEV-Hub item.** During this stage I created a stray `technical-debt` item titled "x" (id 2) in project 24. I closed it with a note, but did not delete it. It needs deleting by you (I did not delete without asking).

None of these changes the design, so the build does not go back to Plan.

## Findings outside this item
- **Token distribution across containers (Q3 note).** Recorded in the scope and plan as a risk. Filing as a separate item before a rollout is recommended. Not filed here.
- **Stored `dev_hub_url` and `dev_hub_api_key` values** in the `dev_hub_stream_settings` meta value are ignored but not deleted. Recommended as a follow-up cleanup. Not filed here.

## DEV-Hub filed in this stage
- `[1] Replace the fake Pi-Hub ingest in the streaming tests with the real [544] endpoint` (technical-debt, project 24), enabled by `[544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams` (blocks).
- `[2] x` (technical-debt, project 24): created by mistake, closed, to be deleted by the user.
