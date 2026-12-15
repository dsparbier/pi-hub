---
artefact: scope
item: enhancement-424
ref: "[424] Decide pi-hub logging menu model: exception or page conversion"
project: pi-hub
version: 2
status: final
supersedes: scope-v1.md
based_on: []
created: 2026-12-15T10:50:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [424] Decide pi-hub logging menu model: exception or page conversion

Version 2 records the answers to scope v1: Q1 a (confirm D13, close as resolved) and Q2 a (add the exception note to the manifest).

## Decision
Logs stays a modal viewer, opened from the footer Logs item. This is the documented exception D13 (option a) in `~/projects/_fleet/FLEET-UI-DECISIONS.md`, dated 2026-10-18. Option (b), a three-sub-item page, waits for [547] and [548].

## In scope
- Add the exception note to `docs/UI_MANIFEST.md` section 6.9 (done in this run; a two-line insertion, no code change).
- Close [424] as resolved in DEV-Hub, citing D13.

## Out of scope
- Converting Logs to a page (option b).
- Any change to `src/App.jsx` or the LogViewer code.
- Changes to the fleet files in `~/projects/_fleet`.

## Acceptance criteria
1. The modal decision for Pi-Hub is recorded as D13 (a) in DEV-Hub [424].
2. `docs/UI_MANIFEST.md` section 6.9 states the exception and cites D13 (verified by `git diff`).

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Docs | `docs/UI_MANIFEST.md` section 6.9 | Two-line exception note. |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| Fleet decision D13 | `~/projects/_fleet/FLEET-UI-DECISIONS.md` | available | decision table row D13 | Basis of the exception | use |

## Constraints and fleet rules that apply
- Docs commit rules (`~/.claude/docs-version-control.md`): `docs/UI_MANIFEST.md` is an ordinary doc, not a versioned document, so there is no version bump and no tracker row.
- Cross-project scope: the fleet decision is read, not changed.

## Risks
- None beyond a reader missing the exception. The note removes that risk.

## Questions
- Q1: answered a (close on D13)
- Q2: answered a (manifest note)

## Fast path
Eligible: a docs-only change of two lines in one project, no schema, API or dependency change, no open question. Plan and build are the note itself.
