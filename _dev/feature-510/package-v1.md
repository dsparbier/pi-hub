---
artefact: package
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 1
status: final
based_on: [verify-v1.md]
---

# Package: [510] Pi-Hub agent client API key management

- Version: agent **api-v0.4.0** (0.3.4 to 0.4.0, minor: new routes). UI unchanged, so no `ui-` tag.
- Commit: `ca60016` on `main`, pushed to `origin/main`. Tag `api-v0.4.0` pushed (`257ae441…`).
- Release: DEV-Hub release `api-0.4.0` (id 8, project 24) created; [510] added.
- Gate: PyTest 75 passed, coverage 73% (`docs/test-reports/pytest-0.4.0.txt`). The release gate `--clean` (fresh venv) is still to run before the release is marked ready.
- Documentation check: no `scripts/docs_check.py` in pi-hub. The change touches `docs/test-reports/` only. Rules checked by hand: no versioned document edited; no new versioned document beyond the test report; the report records its commit.
- Rollback point: `api-v0.3.3` (agent 0.3.3). The Pi is on `api-v0.3.4` (agent 0.3.4) at `87ffb94` plus the bug-928 state.
- Schema: the `agent_client_keys` table is additive (`CREATE TABLE IF NOT EXISTS`). Rolling back the code leaves an unused table; it can be dropped by hand.
