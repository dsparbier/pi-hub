---
artefact: document
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 1
status: final            # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["package-v1.md"]
created: 2026-12-15T06:45:14Z
agent: claude-code
device: ubuntu-wsl
---

# Document: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## DEV-Hub item
- Notes added: 2026-12-15 dev-cycle note on [155] (built in 1.9.1, commit a0d0cb7).
- Acceptance criteria met: 1 to 5 (see verify-v1.md, "Acceptance criteria").

## Documentation updated (as-is state)
| Document | Change |
|---|---|
| `docs/UI_MANIFEST.md` | Removed the `WidgetPlaceholder.jsx / .module.css  # Phase 2 placeholder` line from the components tree (done in Build, committed in a0d0cb7). |
| `docs/Project-Tracker.md` | Current version line now UI 1.9.1 (`ui-v1.9.1`); session log entry for [155] (done in Package, committed in a0d0cb7). |
| `.claude/CLAUDE.md` | Removed `WidgetPlaceholder` from the repo-structure list of `src/components/` (this commit). |

Checked and left unchanged:
- `docs/UI_MANIFEST.md` line 402 ("reserved for Phase 2 data integration") refers to the service `category` field, not the removed component. It stays.
- `.claude/memory.md` and `docs/PLAN-monitoring-consolidation.md` mention "placeholder" only for env values, not this component.
- No README or guide in the repo describes the placeholder widgets.

## API documentation
- API touched: no

## EA artefacts
| Code | Version | File | Written by | Knowledge-Hub |
|---|---|---|---|---|
| None impacted | | | | No architecture deliverable changed (UI component removal only). The Opportunities register row shows `Impact: None`. |

`ea-repo/` does not exist in this project, so no analysis document is versioned here. Nothing to publish at Close.

## Decisions recorded
- DR-0072: pi-hub, [155] Phase 2 placeholder widgets: delete, wire in, or park (Q1). Status: decided (option a).
- DR-0073: dev-cycle, the stub check counts only the item's own STUB markers (Q2 a). Status: decided. Tooling change in `~/.claude/skills/dev-cycle`, with regression tests in `~/.claude/skills/dev-cycle/tests/test_stub_scope.py`.
- Plan approval for [155] was given in chat and recorded in the gate. No separate register entry (it is an approval, not a decision).
- Dashboard: refreshed after this commit (Q1 and Q2 actioned; plan approval actioned; no open questions for [155]).

## Technical debt and other findings filed
- None. The stub check failure is fixed in dev-cycle tooling under Q2, so there is nothing left to file.

## Docs commit
- SHA: (recorded after the commit below)
- Documentation check: no versioned documents were added (`docs/` and `.claude/` edits only), so the documentation rules are not triggered and no `docs-` tag applies. The project has no `scripts/docs_check.py`.
- Snapshot tag: none (no versioned documents added)
