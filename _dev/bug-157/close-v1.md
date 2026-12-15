---
artefact: close
item: bug-157
ref: "[157] Adding a service/group with a duplicate label collides IDs"
project: pi-hub
version: 1
status: final
supersedes: null
based_on: ["scope-v1.md"]
created: 2026-12-15T10:25:00Z
agent: claude-code
device: ubuntu-wsl
---

# Close: [157] Adding a service/group with a duplicate label collides IDs

## Outcome
Resolved as obsolete in DEV-Hub. No code change.

## Why Build to Document did not run
Scope found nothing to build. The add-service and add-group handlers are not in the live app. The only service editor, `src/components/ManageServices.jsx`, is reachable only from the dead `src/components/Sidebar.jsx`. Evidence is in `scope-v1.md`.

## Decision
Q1 (how to close) was answered in chat by the user: resolve as obsolete. The dashboard ledger item for it is recorded as actioned.

## Follow-ups
Dead code (`ManageServices.jsx`, `Sidebar.jsx`) is tracked under [992] Dashboard.jsx and HealthPanel.jsx are dead code that still hard-code a 6 s health timeout, and [990] UI_MANIFEST section 6.2.
