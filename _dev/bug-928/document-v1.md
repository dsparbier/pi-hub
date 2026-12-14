---
artefact: document
item: bug-928
ref: "[928] Pi-Hub console ships default agent keys in the browser bundle"
project: pi-hub
version: 1
status: final
based_on: [package-v1.md]
---

# Document: [928] Pi-Hub console ships default agent keys in the browser bundle

## Updated
- `docs/AGENT.md`: console keys are set in `.env` and added by nginx. The WebSocket section describes the header path and the first-frame path.
- `.env.example`: the console proxy keys (`SVC_*_KEY`, optional `SVC_AI_HUB_KEY`); the agent keys are now server-side.
- `docs/ACCESS-ALIGNMENT_v001.md`: A1 marked done in UI 1.8.3 / api 0.3.4 (commit `bd5244b`). Rotation of the defaults stays deferred (D7).
- `docs/Project-Tracker.md`: version line and session entry (committed with the code).
- `.claude/memory.md`: a note on the console proxy and the admin allowlist.
- Project memory: `console-keys-mode-a.md`.

## EA artefacts
Skipped. No architecture change in the component model (the agent and the console already existed).

## Not updated
- `.claude/CLAUDE.md` (the project primer) is out of date: it still names `nginx.conf` and says there is no test suite. Left for the user to decide (it is a project file; flagged in the report).
