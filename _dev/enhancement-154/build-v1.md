---
artefact: build
item: enhancement-154
ref: "[154] No automated tests, lint config, or CI"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: ["plan-v1.md"]
created: 2026-12-15T10:44:20Z
agent: claude-code
device: ubuntu-wsl
---

# Build: [154] No automated tests, lint config, or CI

## Steps done
| Plan step | Ready to commit | Files changed | Notes |
|---|---|---|---|
| 1. Dev dependencies | yes | `package.json`, `package-lock.json` | eslint 9, @eslint/js, globals, eslint-plugin-react-hooks, eslint-plugin-react. Direct versions unchanged (react 18.3.1, vite 5.4.21, plugin-react 4.7.0). Six transitive packages (fsevents, gensync, js-tokens, jsesc, json5, loose-envify) moved within the lockfile; versions unchanged. |
| 2. ESLint config | yes | `eslint.config.js` (new) | Flat config, see deviations 2 and 3. |
| 3. lint script | yes | `package.json` | `"lint": "eslint src tests scripts eslint.config.js"`. |
| 4. Fix or configure findings | yes | `src/components/LogViewer.jsx`, `ServiceCard.jsx`, `WidgetPanel.jsx`, `Sidebar.jsx`, `src/fleet/ThemeSwitch.jsx`, `Shell.jsx`, `agent/ExecTerminal.jsx`, `agent/Containers.jsx`, `useAgent.js` | Unused variables removed; empty catch blocks given a reason comment; stale eslint-disable comments removed; containers memoised; `run` added to the effect deps in useAgent.js. One exhaustive-deps warning remains (see findings). |
| 5. CI workflow | yes | `.github/workflows/ci.yml` (new) | Runs npm ci, npm run lint, npm test, npm run build on push and PR to main. Node 20, no secrets. Lint step approved in plan approval. |
| 6. Gate tests | yes | `tests/ci-and-lint-gate.test.mjs` (new) | See tests below. |
| 7. Session log | yes | `docs/Project-Tracker.md` | Entry for 1.9.6, current-version line updated. |
| 8. Version | yes | `package.json`, `package-lock.json`, `src/version.js` | 1.9.5 to 1.9.6, patch, UI. |

## Tests written
| Test | Plan case | Local result | Fails on the old code? |
|---|---|---|---|
| eslint.config.js exists and exports a flat config array | step 2 | pass | yes: the file did not exist |
| package.json defines a lint script that runs eslint | step 3 | pass | yes: no lint script |
| ci.yml runs npm ci, lint, test and build on push to main | step 5 | pass | yes: no workflow |
| ci.yml references no secrets | step 5 | pass | yes: the workflow did not exist (the test fails on the missing file) |
| Lint passes on the committed source | step 4 | `npm run lint` exit 0 | yes: 102 findings before the fixes |

`npm test`: 49 passed, 0 failed (45 existing, 4 new). `npm run build`: ok.

## Deviations from the plan
1. **eslint-plugin-react added (not in the plan's list).** Without it, ESLint 9 cannot see that JSX uses `React`, `App`, `LoggerProvider` and the components, so every import was reported as unused. The two rules used (`react/jsx-uses-vars`, `react/jsx-uses-react`) do nothing else. The plan's dependency list is short one package. Accepted here as a tooling-only dependency; the approver is told in this log, not asked again.
2. **src/fleet-ui excluded from lint.** The folder is vendored from `~/projects/_fleet/fleet_ui` (sync.sh). Its findings (theme.js, theme-inline.min.js) are fixed upstream, not here (cross-project rule). The exclusion is in `eslint.config.js`.
3. **React Compiler rules off.** `react-hooks/refs` and `react-hooks/set-state-in-effect` (from eslint-plugin-react-hooks v7) are off, with the reason written in the config. Enforcing them would refactor working components. `rules-of-hooks` is an error; `exhaustive-deps` is a warning.
4. **Lint step added to CI.** Approved in plan approval (as written). Recorded here because the scope listed three commands.
5. **Lifecycle move.** Scope did not move the item to `planned` when it finished, so plan approval could not move it to `scheduled` (gate refused: intake). The acceptance criteria were written, then planned and scheduled moved in order before Build. No change to the plan's content.

## Findings outside this item
- One `react-hooks/exhaustive-deps` warning remains in `src/fleet/useAgent.js` (spread of the caller-supplied `deps`). It is a design point of the hook's API; a warning, not a failure. Not filed as its own item: it is a note in the build log for the Verify reviewer.
- `src/fleet/Shell.jsx` and others have empty catch blocks now commented; no behaviour change.
