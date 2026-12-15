---
artefact: close
item: feature-510
ref: "[510] Pi-Hub agent client API key management"
project: pi-hub
version: 1
status: final
based_on: [validate-v1.md]
---

# Close: [510] Pi-Hub agent client API key management

- Version live: agent **0.4.0** (`api-v0.4.0`), commit `48950de` on the Pi. UI unchanged.
- DEV-Hub: closed as `done`, resolution "Fixed in api-0.4.0, deployed 2026-12-15". Deployment 8 and test 13 recorded.
- Release: DEV-Hub release `api-0.4.0` (id 8) holds [510]. **Not marked released:** DEV-Hub refuses with "1 item(s) without test evidence", though test 13 (pass) is recorded for [510]. Same refusal for release `1.8.3` (id 7, holds [928]; test 12 recorded). The gate reads something this run cannot see. Needs a look at DEV-Hub's release gate.
- Documentation: `docs/AGENT.md` (managed keys), `docs/ACCESS-ALIGNMENT_v002.md` (A1 and A3 done), `docs/Project-Tracker.md`, `.claude/memory.md`.
- Knowledge-Hub: not applicable (no `docs/kh-publish.json`, no `ea-repo/`).
- Questions: none open for this item.
- Not done in this run: the Decisions dashboard refresh and the Decision Register refresh. See the report.
