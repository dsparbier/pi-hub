---
artefact: document
item: bug-103
ref: "[103] Side-bar menu not displaying new categories categories"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["package-v1.md"]
created: 2026-12-15T07:41:45Z
agent: claude-code
device: ubuntu-wsl
---

# Document: [103] Side-bar menu not displaying new categories categories

## DEV-Hub item
- Notes added: yes. Dated note on [103] Side-bar menu not displaying new categories categories: built in ui 1.9.2 (`c6d1cc3`).
- Acceptance criteria met: 2, 4 and 5 by automated tests and the build. Criteria 1 and 3 (the rendered sidebar and the scroll after a view switch) are not automated; they are the live check in Validate.

## Documentation updated (as-is state)
| Document | Change |
|---|---|
| `docs/Project-Tracker.md` | Done at Package: version line 1.9.2 and a dated session entry. No further change here. |
| `docs/UI_MANIFEST.md` section 6.2 | None made. This change does not alter the section, which already describes the legacy `Sidebar.jsx` rather than the live `Shell`. That pre-existing drift is filed as [990] UI_MANIFEST section 6.2 describes the legacy Sidebar.jsx, not the live Shell sidebar. |
| `README`, `CLAUDE.md`, `.claude/memory.md` | None. Nothing in them describes the Jump-to list. |
| `docs/kh-publish.json` | Not present in this project. Nothing to update; the Knowledge-Hub publish has no guide list to change. |

## API documentation
- API touched: no. The change is UI-only (`src/App.jsx`, `src/config/sidebarGroups.js`). No route, model or auth change in `agent/`.

## EA artefacts
- None impacted. The change adds one pure helper module (`src/config/sidebarGroups.js`) and an import in `src/App.jsx`. It changes no interface, data, deployment, network path or component set. The analysis documents are at package and component level, so none of the change table rows apply. No version was written. Close publishes nothing from this stage.

## Decisions recorded
- DR-0074: [103] Side-bar menu not displaying new categories categories: Q1 which categories are missing (answer a). Decided 2026-12-15. Refs: DEV-Hub `[103] Side-bar menu not displaying new categories categories`, dashboard `pi-hub:Q1`.
- Dashboard: NOT refreshed. The `/decision-dashboard` planner needs the full decision set (27 tracked decisions and the scan candidates). A partial run would mark the rest stale. Q1 is answered, so no open question for the item remains on the board. The refresh is to be done by a full `/decision-dashboard` run, which is the stop report's first line.

## Technical debt and other findings filed
- [990] UI_MANIFEST section 6.2 describes the legacy Sidebar.jsx, not the live Shell sidebar (pi-hub project 24, bug). Pre-existing; not fixed here.

## Docs commit
- SHA: (docs-only, no version bump), recorded after the commit below.
- Documentation check: no `scripts/docs_check.py` in this repo. Rules applied by reading the staged set: no versioned document staged (rules 1, 2, 3 and 5 do not apply); no Mermaid block changed (rule 4); rule 6 holds, the staged index was checked.
- Snapshot tag: none. No versioned documents were added.
