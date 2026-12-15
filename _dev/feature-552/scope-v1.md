---
artefact: scope
item: feature-552
ref: "[552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T04:08:20Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [552] Pi-Hub's own services stream their logs to the Pi-Hub log ingest

## Problem or goal
pi-hub-agent streams its WARNING-and-above log lines to DEV-Hub's central log receiver, using the URL-token method. DEV-Hub is no longer the fleet's log receiver ([DR-0053]): Pi-Hub becomes the central log ingest. The Pi-Hub ingest accepts the log-source token only in the first frame and refuses the URL form ([DR-0056]). So pi-hub-agent must send to the Pi-Hub ingest with the first-frame method. Its own records must carry a source tag so Pi-Hub triage ([550]) can leave them out, and Pi-Hub never files bugs about itself in a loop.

## Current state (as-is)
- `agent/dev_hub_stream.py:_stream_loop` connects to `{dev_hub_url}/ws/logs?token=<token>` (line 126). The token comes from `_get_or_create_token`, which registers or rotates a `pi-hub-agent` log source on DEV-Hub's `/api/log-sources`. This is the URL-token method. The description says it targets DEV-Hub, the receiver being retired.
- `agent/dev_hub_settings.py`: the target URL, API key, enabled flag and level are stored in the metrics DB meta table (`dev_hub_stream_settings`), overridable with `DEV_HUB_URL`, `DEV_HUB_API_KEY`, `DEV_HUB_LOG_STREAMING_ENABLED`. Default URL `http://host.docker.internal:38103`.
- `agent/routes_dev_hub_stream.py`: `GET /dev-hub-stream/status` (read tier) and `PUT /dev-hub-stream/settings` (admin tier) drive the stream.
- `agent/dev_hub_stream.py` queues records through a `logging.Handler` (`DevHubStreamHandler`) and sends each one as a JSON object with `level`, `message`, `logger`, `timestamp`.
- There is no Pi-Hub ingest in this repo. The endpoint is [544], still `planned`. Grep of the repo finds no ingest or first-frame log code.
- The Pi-Hub browser console (`src/`) has an in-app log buffer (`LoggerContext.jsx`). It does not stream anywhere, and its browser holds no keys (Mode A, bug-928).
- Docs and code agree on the agent's WebSocket auth (first frame, `agent/auth.py`), but that is the agent's own server side, not the log client.

## In scope
- `agent/dev_hub_stream.py`: replace the DEV-Hub target with the Pi-Hub ingest target. Send the token in the first frame (`{"token": "..."}`, per the [544] contract), not in the URL. Remove the `/api/log-sources` provisioning and token rotation calls.
- `agent/dev_hub_settings.py` and `agent/routes_dev_hub_stream.py`: rename the target setting to the Pi-Hub ingest URL and token, with the same live-update path. Keep the existing enabled and level settings.
- Each record carries a source tag `pi-hub-agent` so the triage exclusion ([550]) can leave Pi-Hub's own records out.
- Reconnect and error handling as today, with the first-frame rejection (close codes or handshake errors) handled as a bad token.
- Tests: unit tests with a fake ingest (first-frame sent, no token in URL, source tag on every record, reconnect after a rejected token, streaming off by default). The end-to-end check against a real ingest is an integration test, skipped by default.

## Out of scope
- The Pi-Hub ingest endpoint, its token store and its validation: [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams.
- The Pi-Hub log store (temporary files, retention): [546] Pi-Hub central log store on local temporary storage, purged after processing.
- The triage filter and bug filing: [550] Pi-Hub triage: file candidate log errors as DEV-Hub bugs. The exclusion of `pi-hub-agent` records is a rule of [550]; this item supplies the tag.
- DEV-Hub's own intake for Pi-Hub filings: [553] DEV-Hub intake of Pi-Hub triage filings.
- Streaming from the browser console: see question Q2.
- Retiring DEV-Hub's central-log receiver and the other fleet apps' URL-token clients (DR-0053, DR-0056). Those are other projects' work and are filed there.

## Acceptance criteria
<!-- Proposed rewrite of the DEV-Hub acceptance criteria. Criterion 2 is changed: the exclusion is a rule of [550], and this item supplies the tag that rule keys on. Pending Q1, the criteria are copied to DEV-Hub at step 7. -->
1. pi-hub-agent sends its WARNING-and-above records to the Pi-Hub ingest, with the token in the first frame and not in the URL. Tests use a fake ingest; a real-ingest integration test is skipped by default.
2. Every record shipped carries the source `pi-hub-agent`, so the [550] triage exclusion can drop Pi-Hub's own records (test on the record shape).
3. A rejected token closes the connection and the stream reconnects with backoff; no record is sent before the first frame (test with a fake ingest).
4. Streaming is off by default. With it off, no connection is opened (test).
5. Changing the target URL or token through `PUT /dev-hub-stream/settings` restarts the stream at once (test).
6. Nothing in the agent calls DEV-Hub's `/api/log-sources` any more (test: no request to that path).

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Log client | `agent/dev_hub_stream.py` | Target, first-frame auth, source tag, token provisioning removed |
| Settings | `agent/dev_hub_settings.py`, `agent/config.py` | Ingest URL and token keys; defaults from env |
| Routes | `agent/routes_dev_hub_stream.py` | Settings fields renamed; same tiers |
| Compose and env | `docker-compose.yml`, `.env.example` | New ingest URL and token variables; old `DEV_HUB_*` removed |
| Tests | `agent/tests/` (new `test_dev_hub_stream.py`) | Fake ingest tests, plus the skipped integration test |
| Docs | `docs/AGENT.md` | Streaming section: target, first frame, source tag |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| Pi-Hub log ingest: WebSocket, first-frame token, frame format | pi-hub (this project), [544] Pi-Hub log ingest: WebSocket endpoint for fleet log streams (planned) | pending | DEV-Hub's current frame format, as stated on [544]; first-frame token (DR-0056) | Real delivery of records (criterion 1) | stub: the client is built and tested against a fake ingest; the real end-to-end test is skipped until [544] is live |
| Log store: temporary files, retention | pi-hub, [546] Pi-Hub central log store on local temporary storage, purged after processing (planned) | pending | [546] | Nothing in this item; records are received by the ingest | use later (no action here) |
| Triage exclusion of `pi-hub-agent` records | pi-hub, [550] Pi-Hub triage: file candidate log errors as DEV-Hub bugs (planned) | pending | Source tag on each record (this item) | Criterion 2 | stub: this item adds the tag; the rule is applied in [550] |
| Token provisioning for the agent | Unknown: see Q3 | unknown | None yet | The agent's first frame | question (Q3) |

The item cannot go live in full until [544] is built. Scope's status is `pending`, so the fast path is ruled out.

## Constraints and fleet rules that apply
- HTTP-only between containers. The agent reaches the Pi-Hub ingest through a published host port, `host.docker.internal` for the same host, or a `*.pi-hub.local` name. No shared Docker network.
- Secrets are read at run time from the central secrets file or the project `.env`. Nothing is written to settings, memory or chat (`~/projects/CLAUDE.md`).
- Decisions: DR-0053 (Pi-Hub is the central ingest), DR-0056 (first-frame token only), DR-0057 (store is not SQL-Hub). The agent's own metrics DB is SQL-Hub.
- Log records stay in the agent's own console logging (`docker logs`). Streaming is a mirror of WARNING-and-above, as before.
- Tests run without live services (`~/projects/CLAUDE.md`, "Functions in development must be tested before release").
- Cross-project: the DEV-Hub side (retiring the receiver, [553]) and the other clients (DR-0056 list) are filed in their own projects, not changed here.

## Risks
- The ingest contract on [544] is still planned. If it changes, the client needs a new version. Mitigation: the frame format and first-frame token are taken from the [544] description and checked at build.
- Turning streaming on before [544] is live would send records to nothing. Mitigation: streaming stays off by default and the settings say so.
- Criterion 2 cannot be met by this item alone, because the exclusion is in [550]. Mitigation: the AC change is shown above and needs the user's approval (Q1).
- The `pi-hub-agent` token, if stored in the DB meta table, would be a secret at rest in SQL-Hub. Mitigation: env-only storage (Q3).

## Questions
- Q1: sequencing. Build now or wait for the ingest?
- Q2: console logs. In this item or a follow-up?
- Q3: where the agent's ingest token comes from.
