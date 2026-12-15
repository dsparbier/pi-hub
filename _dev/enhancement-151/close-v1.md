---
artefact: close
item: enhancement-151
ref: "[151] No confirmation before destructive delete actions (services/groups)"
project: pi-hub
status: final
created: 2026-12-15T11:00:00Z
agent: claude-code
device: ubuntu-wsl
---

# Close: [151] No confirmation before destructive delete actions (services/groups)

**Outcome:** resolved as obsolete in DEV-Hub (status `done`), on the user's answer to Q1 (a).

**Why Build to Document did not run:** the delete actions are in `src/components/ManageServices.jsx` and `src/components/EditLayout.jsx`, which the live app does not import. The live console has no service or group delete action, so there was no live behaviour to protect with a confirmation.

**Follow-up:** none filed. If dead components are to be removed, that needs its own DEV-Hub item.
