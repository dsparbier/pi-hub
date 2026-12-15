---
artefact: brief
item: bug-990
ref: "[990] UI_MANIFEST section 6.2 describes the legacy Sidebar.jsx, not the live Shell sidebar"
project: pi-hub
version: 1
status: final
supersedes: null
based_on: []
created: 2026-12-15T10:35:00Z
agent: claude-code
device: ubuntu-wsl
---

# Brief: [990] UI_MANIFEST section 6.2 describes the legacy Sidebar.jsx, not the live Shell sidebar

## What and why
`docs/UI_MANIFEST.md` section 6.2 documents `src/components/Sidebar.jsx`, which the app does not render. The live sidebar is `src/fleet/Shell.jsx`, fed by `src/App.jsx`. The section is rewritten to describe the live sidebar.

## Fast-path check
- [x] A bug, a small docs-only change
- [x] One file (`docs/UI_MANIFEST.md`)
- [x] No schema, public API, architecture or dependency change
- [x] No pending or unknown dependency
- [x] No open question

## Acceptance criteria
1. Section 6.2 names `src/fleet/Shell.jsx` as the live sidebar and says `Sidebar.jsx` is legacy and not rendered.
2. Section 6.2 describes the groups from `App.jsx` (Monitor, then the Jump-to list from `jumpGroups`), the footer (Logs, Settings, Collapse), the rail state stored as `fleet.sidemenu`, and the 900 px drawer.
3. Section 6.2 states that the live side menu keeps no per-group collapse state.
4. No other section of the manifest changes.
5. `npm test` passes unchanged.

## Changes
| File | Change |
|---|---|
| `docs/UI_MANIFEST.md` | Section 6.2 rewritten to describe `src/fleet/Shell.jsx`. Nothing else changed. |

## Tests
No automated test covers the manifest, so none is added. The existing suite (`npm test`) is run as the regression check, and it must still pass. No live services are needed.

## Estimate
1

## Documentation to update
`docs/UI_MANIFEST.md` (this change). No other document.
