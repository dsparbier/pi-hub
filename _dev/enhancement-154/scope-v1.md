---
artefact: scope
item: enhancement-154
ref: "[154] No automated tests, lint config, or CI"
project: pi-hub
version: 1
status: awaiting-approval
supersedes: null
based_on: []
created: 2026-12-15T11:20:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [154] No automated tests, lint config, or CI

## Problem or goal
The item says the repo has no tests, no lint config and no CI. Non-trivial state logic (drag-and-drop, localStorage persistence, health polling) has no coverage, and no linter or pipeline catches regressions such as the collapsed-groups and duplicate-ID bugs.

## Current state (as-is)
- **Tests exist.** `package.json:9` `"test": "node --test tests/*.test.mjs"`. The `tests/` folder has nine files: `check-no-key`, `error-boundary`, `fleet-config`, `health-settings`, `nginx-template`, `no-dead-dashboard`, `no-dead-placeholder`, `pingSource`, `sidebar-jump`.
- **Coverage gap.** No test names drag-and-drop reordering, the localStorage persistence of `ph-*` keys, or the health polling in `src/fleet/useFleetHealth.js` as its subject.
- **No lint.** No ESLint or Prettier config at the repo root. `package.json:11` has `check:keys`, a static check for keys in the bundle, which is the only static check.
- **No CI.** No `.github` directory. The release gate runs at commit time on the developer machine.

## In scope
- Decisions in Q1 (tests), Q2 (lint) and Q3 (CI). Nothing is built until these are answered.

## Out of scope
- Coverage targets (fleet coverage floors are tracked in DEV-Hub, not here).
- A test framework change. The suite stays on `node --test`.

## Acceptance criteria
<!-- Written to DEV-Hub after the answers. -->
1. The decided test, lint and CI parts are each either built and passing, or closed with a reason.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Tests | `tests/*.test.mjs` | Depends on Q1. |
| Lint | `package.json`, a config file | Depends on Q2. |
| CI | `.github/workflows/` | Depends on Q3. |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| GitHub Actions on the repo | GitHub (`dsparbier/pi-hub`) | unknown: not checked whether Actions is enabled | none | CI (Q3 option a) | question (Q3) |

## Constraints and fleet rules that apply
- New code needs automated tests (fleet rule). Any new build step needs its own test or check.
- Tests must not depend on live services (fleet rule). The CI workflow would run `npm test` and `npm run build` only.
- Dependency changes (Q2) need a plan and approval.

## Risks
- A new lint config can report many existing findings at once. Q2 (a) needs its first run to be reviewed before the rules are enforced.
- CI on GitHub would be the first run outside the Pi; it needs no secrets.

## Questions
- Q1: are the tests part closed, since the suite exists
- Q2: add ESLint or keep no linter
- Q3: add a GitHub Actions workflow or keep the commit-time gate only

## Fast path
Not eligible: three questions are open, and the lint and CI parts change dependencies or add files.
