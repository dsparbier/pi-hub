---
artefact: scope
item: enhancement-154
ref: "[154] No automated tests, lint config, or CI"
project: pi-hub
version: 2
status: final
supersedes: scope-v1.md
based_on: []
created: 2026-12-15T11:30:00Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [154] No automated tests, lint config, or CI

Version 2 records the answers to scope v1: Q1 a, Q2 a, Q3 a.

## Decisions
- **Tests (Q1 a):** the tests part is closed. The suite exists (`npm test`, nine files). The coverage gap is filed as [744] Add tests for drag-and-drop, localStorage persistence and health polling. It is not built here.
- **Lint (Q2 a):** add ESLint with the React hooks rules, run from `npm run lint`.
- **CI (Q3 a):** add a GitHub Actions workflow that runs `npm ci`, `npm test` and `npm run build` on each push.

## In scope
- ESLint: a flat config file, the dev dependencies (eslint and the React hooks plugin), and a `lint` script in `package.json`.
- GitHub Actions: one workflow file under `.github/workflows/` running `npm ci`, `npm test` and `npm run build`.
- Documentation of the new commands in `docs/Project-Tracker.md` (session log).

## Out of scope
- Coverage of drag-and-drop, persistence and health polling: [744].
- Fixing findings that the first ESLint run reports. Those are reviewed in the build stage, and any rule the team does not want is turned off in the config, not by editing source to fit.
- A changed test framework. The suite stays on `node --test`.

## Acceptance criteria
1. `npm run lint` runs ESLint on `src/` with the React hooks rules and exits 0 on the committed code, or exits non-zero only on findings listed in the plan.
2. `.github/workflows/ci.yml` runs `npm ci`, `npm test` and `npm run build` on push and pull request to `main`, and the workflow passes on its first run after push.
3. The tests part of [154] is closed, and [744] is filed for the coverage gap.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| Lint | `eslint.config.js` (new), `package.json` | New config, dev dependencies, `lint` script. |
| CI | `.github/workflows/ci.yml` (new) | One workflow. |
| Docs | `docs/Project-Tracker.md` | One session-log entry. |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| ESLint and React hooks plugin | npm registry | available | npm packages | Lint | use |
| GitHub Actions on `dsparbier/pi-hub` | GitHub | unknown: whether Actions is enabled is not verified from here | GitHub Actions workflow file | CI | question: first push shows it (criterion 2) |

## Constraints and fleet rules that apply
- New code needs automated tests. The config and workflow are checked by running them, not by a unit test, and the report says so.
- Tests and CI must not depend on live services. The workflow uses only `npm ci`, `npm test` and `npm run build`, with no secrets.
- Dependency changes need the plan and approval (Plan stage).

## Risks
- The first ESLint run may report many findings. The plan sets the rule set and how findings are handled.
- The first Actions run happens only after push, and push needs GitHub credentials this session lacks. Criterion 2 is therefore verified after the user pushes.

## Questions
- None open. Q1, Q2 and Q3 are answered and actioned.

## Fast path
Not eligible: the change adds dev dependencies and a new workflow.
