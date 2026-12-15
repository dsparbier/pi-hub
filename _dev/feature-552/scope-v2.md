---
artefact: scope
item: feature-552
ref: "[552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest"
project: pi-hub
version: 2
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: scope-v1.md
based_on: ["scope-v1.md"]
created: 2026-12-15T04:17:45Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest

## Answers that shape this version
- **Q1 (build now):** the agent side is built now. Streaming stays off until the Pi-Hub ingest [544] is live.
- **Q2 (console logs):** agent only. Browser console logging is out of this item and goes to a follow-up item. Taken as the recommendation (see the note in the cycle report).
- **Q3 (token):** an environment variable in the pi-hub `.env`, `PI_HUB_LOG_TOKEN`. The user noted that monitoring agents must be installed in every container, not only Application-Fleet containers. So the token must reach many containers, and the design must not assume one host with one agent. See Risks.

## Problem or goal
pi-hub-agent streams its WARNING-and-above log lines to DEV-Hub's central log receiver, using the URL-token method. DEV-Hub is no longer the fleet's log receiver ([DR-0053]). The Pi-Hub ingest accepts the log-source token only in the first frame and refuses the URL form ([DR-0056]). So pi-hub-agent must send to the Pi-Hub ingest with the token in the first frame. Its records carry a source tag, so Pi-Hub triage ([550]) can leave them out and Pi-Hub never files bugs about itself.

## Current state (as-is)
- `agent/dev_hub_stream.py:_stream_loop` connects to `{dev_hub_url}/ws/logs?token=<token>` (line 126). `_get_or_create_token` registers or rotates a `pi-hub-agent` log source on DEV-Hub's `/api/log-sources`. That is the URL-token method, aimed at a receiver being retired.
- `agent/dev_hub_settings.py`: target URL, API key, enabled flag and level are stored in the metrics DB meta table (`dev_hub_stream_settings`). Overridable with `DEV_HUB_URL`, `DEV_HUB_API_KEY`, `DEV_HUB_LOG_STREAMING_ENABLED`. Default URL `http://host.docker.internal:38103`.
- `agent/routes_dev_hub_stream.py`: `GET /dev-hub-stream/status` (read tier) and `PUT /dev-hub-stream/settings` (admin tier).
- `agent/dev_hub_stream.py`: records are queued by `DevHubStreamHandler` (a `logging.Handler`) and sent as JSON objects with `level`, `message`, `logger`, `timestamp`.
- There is no Pi-Hub ingest in this repo. [544] is `planned`. Nothing in the repo implements ingest or first-frame log code.
- The browser console (`src/`) keeps an in-app log buffer (`LoggerContext.jsx`) and streams nothing. Its browser holds no keys (Mode A, bug-928).

## In scope
- `agent/dev_hub_stream.py`: send to the Pi-Hub ingest, with the token in the first frame (`{"token": "..."}`, per the [544] contract). Remove the `/api/log-sources` provisioning and token rotation.
- `agent/dev_hub_settings.py`, `agent/routes_dev_hub_stream.py`, `agent/config.py`: the target becomes the Pi-Hub ingest URL and token. The token is read from `PI_HUB_LOG_TOKEN` and is never stored in the DB meta table. The enabled and level settings stay as they are, with the same live-update path.
- Every shipped record carries `source: "pi-hub-agent"`.
- Reconnect and rejected-token handling as today, with a rejected first frame treated as a bad token.
- `docker-compose.yml`, `.env.example`: `PI_HUB_LOG_URL` and `PI_HUB_LOG_TOKEN` added. `DEV_HUB_*` log settings removed.
- Tests (new `agent/tests/test_dev_hub_stream.py`): unit tests against a fake ingest, and one real-ingest integration test, skipped by default.
- `docs/AGENT.md`: the streaming section, with target, first frame, source tag and token variable.

## Out of scope
- The Pi-Hub ingest endpoint, token validation and token store: [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams.
- The log store: [546] Pi-Hub central log store on local temporary storage, purged after processing.
- The triage filter and bug filing, including the exclusion of `pi-hub-agent` records: [550] Pi-Hub triage: file candidate log errors as DEV-Hub bugs. This item supplies the tag.
- DEV-Hub's intake of Pi-Hub filings: [553] DEV-Hub intake of Pi-Hub triage filings.
- Browser console log streaming. Filed as a follow-up item when the user agrees (Q2).
- Installing the monitoring agent in containers beyond pi-hub-agent, and the per-container token distribution. Not in this item. See Risks.
- Retiring DEV-Hub's receiver and the other apps' URL-token clients (DR-0053, DR-0056). Those belong to their own projects.

## Acceptance criteria
<!-- Proposed replacement for the DEV-Hub criteria. Criterion 2 changes, because the exclusion is a rule of [550]; this item supplies the tag. Written to DEV-Hub at step 7 of Scope. -->
1. pi-hub-agent sends its WARNING-and-above records to the Pi-Hub ingest, with the token in the first frame and not in the URL. Tests use a fake ingest. A real-ingest integration test is skipped by default.
2. Every shipped record carries `source: "pi-hub-agent"`, so the [550] triage exclusion can drop Pi-Hub's own records (test on the record shape).
3. A rejected token closes the connection, and the stream reconnects with backoff. No record is sent before the first frame (test with a fake ingest).
4. Streaming is off by default, and with it off no connection is opened (test).
5. Changing the target URL through `PUT /dev-hub-stream/settings` restarts the stream at once (test). The token is never accepted or stored through the API (test).
6. The agent does not call DEV-Hub's `/api/log-sources` (test: no request to that path).
7. With `PI_HUB_LOG_TOKEN` unset, streaming does not start and the status reports why (test).

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Log client | `agent/dev_hub_stream.py` | Target, first-frame auth, source tag, provisioning removed |
| Settings | `agent/dev_hub_settings.py`, `agent/config.py` | Ingest URL from env; token from env only |
| Routes | `agent/routes_dev_hub_stream.py` | Target field renamed; token not accepted |
| Compose and env | `docker-compose.yml`, `.env.example` | `PI_HUB_LOG_URL`, `PI_HUB_LOG_TOKEN`; `DEV_HUB_*` log settings removed |
| Tests | `agent/tests/test_dev_hub_stream.py` (new) | Fake-ingest tests; skipped integration test |
| Docs | `docs/AGENT.md` | Streaming section |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| Pi-Hub log ingest: WebSocket, first-frame token, frame format | pi-hub, [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams (planned) | pending | Frame format as stated on [544]; first-frame token (DR-0056) | Real delivery (criterion 1) | stub: client built and tested against a fake ingest; the real end-to-end test is skipped until [544] is live |
| Log store | [546] Pi-Hub central log store on local temporary storage (planned) | pending | [546] | Not used here; records are received by the ingest | none in this item |
| Triage exclusion of `pi-hub-agent` | [550] Pi-Hub triage: file candidate log errors as DEV-Hub bugs (planned) | pending | `source` tag on each record (this item) | Criterion 2 | stub: this item adds the tag; the rule is applied in [550] |
| Agent token | Operator, via `.env` (Q3) | available | `PI_HUB_LOG_TOKEN` | First frame | use |

The item cannot run end to end until [544] is built. Scope status is `pending`, so the fast path is ruled out.

## Constraints and fleet rules that apply
- HTTP-only between containers. The agent reaches the Pi-Hub ingest through a published host port, `host.docker.internal` on the same host, or a `*.pi-hub.local` name. No shared Docker network.
- Secrets come from the project `.env` at run time. Nothing is copied into settings, memory, DB or chat (`~/projects/CLAUDE.md`). The token is not in a URL (DR-0056).
- Decisions: DR-0053 (Pi-Hub is the central ingest), DR-0056 (first-frame token only), DR-0057 (store is not SQL-Hub). Streaming stays a mirror of the agent's console logs at WARNING and above.
- Tests run without live services (`~/projects/CLAUDE.md`).
- Cross-project: DEV-Hub's receiver and the other clients (the DR-0056 list) are filed in their own projects.

## Risks
- **Token spread across many containers (user note, Q3).** Monitoring agents must run in every container, not only Application-Fleet ones. A token in each `.env` means rotation is a manual edit on every host, and one leak exposes the ingest for all of them. Mitigation in this item: the token is env-only and never logged or stored. The per-container rollout and any per-source tokens are a separate decision and need their own item before the rollout starts.
- **Contract drift.** [544] is planned. If its contract changes, the client changes too. Mitigation: the frame and first-frame rules come from the [544] description and are checked at build.
- **Early enablement.** Turning streaming on before [544] is live sends records nowhere. Mitigation: off by default, and the status says so.
- **Criterion 2 is not met by this item alone.** Mitigation: the rewrite above, which the user has accepted through Q1.

## Questions
- None open. Q1, Q2 and Q3 are answered (Q2 by the recommendation; see the cycle report).
