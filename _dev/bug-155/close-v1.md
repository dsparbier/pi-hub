---
artefact: close
item: bug-155
ref: "[155] Unhandled JSON.parse crashes app on corrupted localStorage"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T07:46:57Z
agent: claude-code
device: ubuntu-wsl
---

# Close: [155] Unhandled JSON.parse crashes app on corrupted localStorage

Build to Document did not run. Nothing to build: the described code is gone and the parse sites are already guarded. The user chose option a at scope question Q1 (`_dev/bug-155/questions.yaml`).

## DEV-Hub
- Status: resolved (bug)
- Lifecycle: not moved. There was no release, test result or deployment in this project to justify it (dev-scope, "Nothing to build").
- Release marked released: not applicable (no release).
- Resolution notes: "Already fixed in the current code. src/App.jsx no longer reads ph-services, ph-groups or ph-sidebar-open (rebuilt in 19d356c). Every localStorage parse is guarded: src/hooks/useConfig.js:28, src/hooks/useWidgetConfig.js:10, src/fleet/useAgent.js:99, src/fleet/agent/AuditView.jsx:15. The render-crash gap (no error boundary) is filed as [991] No error boundary: any render error blanks the whole app."

## Documentation updated with deployment details
| Document | Change |
|---|---|
| None | No documentation describes the removed keys. Nothing to update. |

## Knowledge-Hub
Nothing published. The close made no document change, so no page is created or updated.

Older pages outside the scheme (for the Director to delete): None

## Items filed during the cycle
- [991] No error boundary: any render error blanks the whole app (pi-hub project 24, bug, open)

## Summary
[155] is closed as resolved. Its described defect is not in the current code: the parse sites it names were removed in the rebuild (19d356c), and every localStorage parse left is inside try/catch. The one real gap that remains, a render error with no error boundary, is filed as [991]. No code, version or deployment changed for this item. The next run should not re-open [155] from its old description.
