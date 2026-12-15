---
artefact: plan
item: enhancement-154
ref: "[154] No automated tests, lint config, or CI"
project: pi-hub
version: 1
status: awaiting-approval
supersedes: null
based_on: [scope-v2.md]
created: 2026-12-15T11:40:00Z
agent: claude-code
device: ubuntu-wsl
---

# Plan: [154] No automated tests, lint config, or CI

## Stubs
No stubs: all dependencies available. The ESLint packages come from npm, and the workflow is a file in this repo. GitHub Actions is not a stub: the first push shows whether it runs (scope criterion 2).

## Approach
Add ESLint as a flat config with the JavaScript recommended rules, the React hooks rules and browser globals, and a `lint` script. Add one GitHub Actions workflow that runs the same commands as the local gate. Add two small tests that check the new files exist and say the right things, so a later edit cannot remove the gate silently.

Rejected alternatives:
- Prettier as well: formatting is not what the item asks for; left out.
- A new test framework: the suite stays on `node --test` (scope out of scope).
- Running lint through a pre-commit hook: the commit gate is a fleet process, not a repo hook.

## Steps
1. **Add dev dependencies.** Run `npm install --save-dev eslint@9 @eslint/js globals eslint-plugin-react-hooks`. Files: `package.json`, `package-lock.json`. Done when `npm ci` succeeds from a clean checkout.
2. **Add the ESLint config.** New file `eslint.config.js` (flat config): `@eslint/js` recommended, `eslint-plugin-react-hooks` rules-of-hooks and exhaustive-deps, `globals.browser`, `globals.node` for `scripts/` and `tests/`, and `ignores: ['dist', 'node_modules']`. Done when `npx eslint --print-config src/App.jsx` prints a config.
3. **Add the `lint` script.** `package.json` scripts: `"lint": "eslint src tests scripts"`. Done when `npm run lint` runs ESLint and exits.
4. **Fix or configure the findings.** Run `npm run lint`. Each finding is either fixed in source (a real defect) or the rule is turned off in `eslint.config.js` with a one-line reason. No `eslint-disable` comments are added to source. Done when `npm run lint` exits 0.
5. **Add the CI workflow.** New file `.github/workflows/ci.yml`: triggers `push` and `pull_request` on `main`; runs on `ubuntu-latest` with Node 20; steps `actions/checkout`, `actions/setup-node` (cache npm), `npm ci`, `npm run lint`, `npm test`, `npm run build`. The lint step is added beyond the scope's three commands, because the lint gate is pointless if CI skips it; this is recorded here, for the approver to accept or reject. Done when the file parses as YAML and the test in step 6 passes.
6. **Add tests for the gate.** New file `tests/ci-and-lint-gate.test.mjs`, with the cases in the test table. Done when `npm test` includes it and passes.
7. **Update the session log.** `docs/Project-Tracker.md`: one entry for the change (version, what was added, the commands).
8. **Version.** Bump `package.json` and `src/version.js` from 1.9.5 to 1.9.6 (see Versioning), in one commit.

## Test cases
| Test | Step | Behaviour | Failure path |
|---|---|---|---|
| `eslint.config.js exists and exports a config array` | 2 | The config file is present and loads as an ESM module. | Missing file or a non-array export fails the test. |
| `package.json defines a lint script that runs eslint` | 3 | `scripts.lint` contains `eslint`. | A missing or renamed lint script fails the test. |
| `ci.yml runs npm ci, lint, test and build on push to main` | 5 | The workflow file names each command and the trigger. | A workflow without one of the commands, or without the push trigger, fails the test. |
| `ci.yml does not reference secrets` | 5 | No `secrets.` text in the workflow. | Any `secrets.` reference fails the test. |
| `lint passes on the committed source` | 4 | Run as the `npm run lint` gate, not in `node --test`: its result is in the verify report. | Any finding not turned off in config fails the gate. |

Tests use only local files. None needs a live service, and the workflow test reads the YAML as text.

## Data, API and config changes
- New file `eslint.config.js`. New file `.github/workflows/ci.yml`.
- `package.json` and `package-lock.json`: new dev dependencies and one script.
- No schema, API or runtime configuration change.

## Versioning
- Bump: patch, component UI. 1.9.5 becomes 1.9.6. The change adds tooling and does not change app behaviour.
- Files that carry the version: `package.json` and `src/version.js`. They are separate strings and must be bumped together (known quirk in the project primer).
- Tag: `ui-v1.9.6`, created at Package, after the user confirms the push.

## Documentation to update (Document stage)
- `docs/Project-Tracker.md`: session-log entry (step 7).
- EA artefacts: skipped (see [594]). The change adds no architecture.

## Estimate and priority
- Estimate: 3.
- Priority: medium (the item's current priority).

## Risks and rollback
- The first lint run may report many findings. Mitigation: step 4 limits rules by config with a reason, not by source edits.
- The workflow may fail on the first push if Actions is not enabled on the repo. Mitigation: the workflow is one file; disabling it is a revert.
- Rollback: revert the commit, or delete `.github/workflows/ci.yml` and `eslint.config.js`, and remove the `lint` script and the dev dependencies.
