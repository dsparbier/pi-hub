---
artefact: close
item: feature-155
ref: "[155] Entire 'Phase 2' widget placeholder system is built but completely unwired"
project: pi-hub
version: 1
status: final            # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["validate-v1.md"]
created: 2026-12-15T07:11:00Z
agent: claude-code
device: ubuntu-wsl
---

# Close: [155] Entire 'Phase 2' widget placeholder system is built but completely unwired

## DEV-Hub
- Item status: `done` (feature). Resolution: "Fixed in UI 1.9.1 (ui-v1.9.1, c320525), deployed 2026-12-15 to pi-hub.local".
- Lifecycle: `deployed`.
- Release 10 (`1.9.1`): `released`, with this item in it.
- Deployment 9 (production, 1.9.1, succeeded). Live validation test result 16 (pass).

## Documentation
- `docs/Project-Tracker.md`: the 2026-12-15 session-log entry now records the deployment (commit range, live checks, DEV-Hub deployment 9, release 10, and the Pi `.env` keys).
- No other document changed.

## Knowledge-Hub publication
- Not published. `docs/kh-publish.json` does not exist in this project, and the project has no `ea-repo/`.
- The fleet standard says to create the file from the standard names on first publication (DR-0027). That would create new guide pages in Knowledge-Hub under `docs/projects/pi-hub`. Whether pi-hub should publish its guides is a decision for you, so I have not created the file or published anything.

## Questions
- Q3 (deploy secrets check) was answered (a) and is actioned. Its note is on the dashboard.

## Artefacts
- Marked `final`: scope v2, plan v1, build v1, verify v1, package v1, document v1, deploy v1, validate v1.
- EA: none (no `ea-repo/`).

## Outcome
- Closed for the cycle. The item is `done` in DEV-Hub and live at UI 1.9.1 on pi-hub.local.
