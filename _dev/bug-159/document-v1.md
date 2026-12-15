---
artefact: document
item: bug-159
ref: "[159] Health refresh interval/timeout/local-domain settings are stored but never applied"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["package-v1.md"]
created: 2026-12-15T07:53:33Z
agent: claude-code
device: ubuntu-wsl
---

# Document: [159] Health refresh interval/timeout/local-domain settings are stored but never applied

## DEV-Hub item
- Notes added: yes. Dated note on [159]: released in ui 1.9.3 (`ff57e6e`, release 12). The console uses the saved refresh and timeout; Local Domain removed.
- Acceptance criteria met: 1 to 6, by the tests and the build. The live polling check is in Validate.

## Documentation updated (as-is state)
| Document | Change |
|---|---|
| `docs/Project-Tracker.md` | Done at Package: version line 1.9.3 and a dated session entry. |
| `docs/UI_MANIFEST.md` | None made. The manifest does not mention the Health Monitoring controls, the refresh interval or the Local Domain field. |
| `README`, `CLAUDE.md`, `.claude/memory.md` | None. Nothing in them describes these controls. |
| `docs/kh-publish.json` | Not present in this project. Nothing to update. |

## API documentation
- API touched: no. The change is UI-only.

## EA artefacts
- None impacted. The change makes an existing setting work, and removes an unused field. It changes no interface, data, deployment, network path or component set. No version was written. Close publishes nothing from this stage.

## Decisions recorded
- DR-0075: [159] ... Q1 apply or remove the refresh and timeout (answer a). Decided 2026-12-15. Refs: DEV-Hub `[159] Health refresh interval/timeout/local-domain settings are stored but never applied`, dashboard `pi-hub:Q1`.
- DR-0076: [159] ... Q2 Local Domain field (answer a). Decided 2026-12-15. Refs: DEV-Hub as above, dashboard `pi-hub:Q2`.
- Dashboard: NOT refreshed. The `/decision-dashboard` planner needs the full decision set, which this run has not loaded. A partial run would mark the rest stale. Both questions are answered, so none is awaiting you on the board. The refresh is to be done by a full `/decision-dashboard` run.

## Technical debt and other findings filed
- [992] Dashboard.jsx and HealthPanel.jsx are dead code that still hard-code a 6 s health timeout (pi-hub project 24, bug). Not fixed here.

## Docs commit
- SHA: recorded after the commit below (docs-only, no version bump).
- Documentation check: no `scripts/docs_check.py` in this repo. Rules applied by reading the staged set: no versioned document staged (rules 1, 2, 3 and 5 do not apply); no Mermaid block changed (rule 4); rule 6 holds.
- Snapshot tag: none. No versioned documents were added.
