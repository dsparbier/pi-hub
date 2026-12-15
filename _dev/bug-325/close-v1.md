---
artefact: close
item: bug-325
ref: "[325] Fix save settings function (console/settings save flow)"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T07:56:36Z
agent: claude-code
device: ubuntu-wsl
---

# Close: [325] Fix save settings function (console/settings save flow)

Build to Document did not run. Nothing to build: the save function the item names does not exist. The user chose option a at scope question Q1 (`_dev/bug-325/questions.yaml`).

## DEV-Hub
- Status: resolved (bug)
- Lifecycle: not moved. No release, test result or deployment in this project to justify it (dev-scope, "Nothing to build").
- Release marked released: not applicable (no release).
- Resolution notes: "Obsolete. Settings has no save function: each field saves on change (src/components/Settings.jsx onSave, src/hooks/useConfig.js setConfig writes ph-config). The item came from Notion with no reproduction steps, and no save failure was found in the code."

## Documentation updated with deployment details
| Document | Change |
|---|---|
| None | No document describes a save step. Nothing to update. |

## Knowledge-Hub
Nothing published. The close made no document change.

Older pages outside the scheme (for the Director to delete): None

## Items filed during the cycle
- None

## Summary
[325] is closed as resolved (obsolete). The item's save function does not exist: Settings saves each change as it is made. No code, version or deployment changed for this item. If a save failure is seen in practice, it needs a new item with steps to reproduce.
