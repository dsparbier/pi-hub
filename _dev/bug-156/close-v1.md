---
artefact: close
item: bug-156
ref: "[156] Sidebar group collapse state is written to localStorage but never read back"
project: pi-hub
version: 1
status: final
supersedes: null
based_on: ["scope-v1.md"]
created: 2026-12-15T09:50:00Z
agent: claude-code
device: ubuntu-wsl
---

# Close: [156] Sidebar group collapse state is written to localStorage but never read back

## Outcome
Resolved as obsolete in DEV-Hub (status `resolved`, 2026-12-15). No code change.

## Why Build to Document did not run
Scope found nothing to build. The code the bug describes is gone: no `ph-collapsed-groups` key is written anywhere in `src/`, and the live shell (`src/fleet/Shell.jsx`) keeps no group collapse state. Evidence is in `scope-v1.md`, "Current state (as-is)".

## Decision
Question Q1 was answered on the Decisions dashboard with "Close: no longer needed". Read as option a, resolve as obsolete (the recommendation). Recorded in `questions.yaml` as `actioned`.

## Follow-ups
- Legacy `src/components/Sidebar.jsx` remains dead code. It is tracked under [990] UI_MANIFEST section 6.2 describes the legacy Sidebar.jsx, not the live Shell sidebar.
- No new DEV-Hub item was filed.

## Central register
Not refreshed in this run. Recorded as a follow-up for the register refresh step.
