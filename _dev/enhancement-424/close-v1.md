---
artefact: close
item: enhancement-424
ref: "[424] Decide pi-hub logging menu model: exception or page conversion"
project: pi-hub
status: final
created: 2026-12-15T10:52:00Z
agent: claude-code
device: ubuntu-wsl
---

# Close: [424] Decide pi-hub logging menu model: exception or page conversion

**Outcome:** resolved in DEV-Hub (status `done`). Decision: keep the Logs modal as the documented exception D13 (a).

**Build to Document:** only a two-line docs note was needed (`docs/UI_MANIFEST.md` section 6.9). No code change. Verification is the `git diff` of that note.

**Follow-ups:** option (b) waits for [547] Pi-Hub central logs query API and [548] Pi-Hub console Logs section: View Logs, Log Configuration, Log Streaming (both planned).
