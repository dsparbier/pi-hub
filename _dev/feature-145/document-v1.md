---
artefact: document
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 1
status: draft
supersedes: null
based_on: ["package-v1.md"]
created: 2026-12-15T11:40:00Z
agent: claude-code
device: ubuntu-wsl
---

# Document: [145] Backg ground monitoring for real monitoring

## DEV-Hub item
- Note added to [145] Backg ground monitoring for real monitoring: built in v0.6.1 (eeb8c37); acceptance criteria 1-8 met, with criterion 7 met for the route only (lifespan branch untested, filed).

## Documentation updated (as-is state)
| Document | Change |
|---|---|
| docs/AGENT.md | Background probes section: the history route returns the newest 1000 rows when the range holds more, oldest first (the text said "oldest first, at most 1000" only). |
| docs/Project-Tracker.md | Already updated in Package: agent 0.6.1 line. |
| README, CLAUDE.md, .claude/memory.md | None: they do not describe the probe routes. |

## API documentation
- API touched: yes (routes `GET /api/services/status`, `GET /api/services/{id}/history`, from feature-145).
- `docs/openapi.json`: not present in this repo, so the check cannot pass. No endpoint documentation file lists these routes. The gap is already tracked as [565] Publish the pi-hub-agent OpenAPI document and guides to Knowledge-Hub. No new item filed for it.
- `docs/kh-publish.json`: not present. The standard-file-name setup (`kh_docs.py init`) was not run in this stage, because it would decide what is published to Knowledge-Hub at Close. This needs a decision: see Findings.

## EA artefacts
- None impacted. The EA set (written 2026-12-15 09:28) already covers the probe table `service_probes` (ERD, DEC, LDD, NCD), the probe interface I-7 / IF-07 (ACD, INTERFACE-CATALOG), and the outbound probe calls (NCD). The history fix changes no schema, interface or deployment.
- Gap found, not re-analysed: the console route `GET /agent/api/services/status` is not in INTERFACE-CATALOG. Filed as [4] pi-hub: EA interface catalog omits the console status route. Close publishes the EA set as it stands; no new EA version was written in this stage.

## Decisions recorded
- DR-0085: [145] history route returns the newest 1000 rows of a range, oldest first (decided 2026-12-15; item reference `[145] Backg ground monitoring for real monitoring`).
- Dashboard refresh: partial. The ledger run log and the item decisions were updated by hand in this session (runlog entries at 11:18, 11:25 and 11:25 UTC, the [145] plan approval actioned, the [153] Defer recorded). The full `/decision-dashboard` refresh, with its DEV-Hub tab writes (about 76 KB of chunk documents), was not run. NOT fully refreshed.

## Technical debt and other findings filed
- [3] pi-hub: service_probes table has no primary key
- [4] pi-hub: EA interface catalog omits the console status route
- [5] pi-hub: PROBE_ENABLED=false lifespan branch is untested
- Existing item, not filed again: [565] Publish the pi-hub-agent OpenAPI document and guides to Knowledge-Hub (covers the missing openapi.json).

## Docs commit
- Documentation-only commit, no version bump. Snapshot tag: none (no versioned documents were added).
- Documentation check: no `scripts/docs_check.py` in this repo; the change adds no versioned document.
