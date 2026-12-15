---
artefact: scope
item: bug-325
ref: "[325] Fix save settings function (console/settings save flow)"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T07:54:25Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [325] Fix save settings function (console/settings save flow)

## Problem or goal
The DEV-Hub item asks for a fix to "the save settings function". Its description says it was migrated from Notion on 2026-09-08 with no detail, and that no save handler was found in `src/components/Settings.jsx`. Scope checked that claim against the current code. The goal is to decide whether a real save defect exists, and if so fix it.

## Current state (as-is)
- `src/components/Settings.jsx` has no Save button and no submit handler. Its `set(key, value)` calls `onSave({ ...config, [key]: value })` straight away (`Settings.jsx:20-21`). Each control saves on change.
- `src/App.jsx:88` passes `onSave={setConfig}`. `setConfig` in `src/hooks/useConfig.js:34-39` merges the update into state and writes `ph-config` to `localStorage` in the same call.
- There is no separate save function to fix, and no failing save path in the code. A write to `localStorage` can throw in private mode or when storage is full. `setConfig` does not catch that, so a write failure would surface as an error in the event handler. This is a real edge, but no report describes it.
- Docs and code agree: the Settings panel has no save step. No doc describes one.

## In scope
- Pending Q1. Nothing is changed until it is answered.

## Out of scope
- Redesigning Settings (a Save and Cancel model), unless Q1 is option c.

## Acceptance criteria
<!-- Final criteria are written after Q1 is answered. -->
1. Pending Q1.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| None for option a or b | | Close or keep open; no code change. |
| Save model (option c only) | `src/components/Settings.jsx`, `src/hooks/useConfig.js` | Hold edits until Save. |

## Dependencies
None.

| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| None | | | | | |

## Constraints and fleet rules that apply
- Bugs are tracked in DEV-Hub only.
- Any code change needs an automated test (`npm test`).
- Reference items as `[id] Name`.

## Risks
- Closing as obsolete (option a) is wrong if the reporter meant something not in the code. Mitigation: the Q1 option b keeps it open for reproduction steps.

## Questions
- Q1: close [325] as obsolete, keep it open for reproduction, or add an explicit Save step (`_dev/bug-325/questions.yaml`).

## Fast path
not eligible: an open question (Q1) is present.
