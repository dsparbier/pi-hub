---
artefact: close
item: feature-145
ref: "[145] Backg ground monitoring for real monitoring"
project: pi-hub
version: 1
status: draft
supersedes: null
based_on: ["validate-v1.md"]
created: 2026-12-15T11:39:00Z
agent: claude-code
device: ubuntu-wsl
---

# Close: [145] Backg ground monitoring for real monitoring

## DEV-Hub
- Item status: done (feature). Resolution: "Fixed in v0.6.1 (agent), deployed 2026-12-15 to pi-hub.local (DEV-Hub deployment 13)".
- Lifecycle: deployed. Test results: gate pass (pytest-gate, 0.6.1), live validation pass (production).
- Release 14 (0.6.1): marked released. Test-file links added for the probe and UI tests.

## Documentation updated with deployment details
| Document | Change |
|---|---|
| docs/Project-Tracker.md | Deployment line added: agent 0.6.1 on pi-hub.local, commit da98f5f, DEV-Hub deployment 13, release 14. |
| docs/AGENT.md | Already describes the probes and routes (Document stage). No further change. |

## Knowledge-Hub
| Document | Result | Page |
|---|---|---|
| ERD | current | pi-hub_erd---entity-relationship-diagram |
| DEC | current | pi-hub_dec---data-entitydata-component-catalog |
| LDD | current | pi-hub_ldd---logical-data-diagram |
| ACD | current | pi-hub_acd---application-communication-diagram |
| SED | current | pi-hub_sed---software-engineering-diagram |
| SDD | current | pi-hub_sdd---software-distribution-diagram |
| NCD | current | pi-hub_ncd---network-and-communications-diagram |
| SCD | current | pi-hub_scd---solution-concept-diagram |

- Guides (User, Installation, Developer, API): NOT published. `docs/kh-publish.json` does not exist. Creating it decides what is published, so it needs the Director's go-ahead. Next step: `kh_docs.py init --project-dir .`, check the list, then `kh_docs.py publish --project-dir .`.
- Older guide pages outside the scheme: not checked (`kh_docs.py legacy` needs the config first).
- EA Central View: the item row is updated to stage Close, status closed.

## Items filed during the cycle
- [3] pi-hub: service_probes table has no primary key (open)
- [4] pi-hub: EA interface catalog omits the console status route (open)
- [5] pi-hub: PROBE_ENABLED=false lifespan branch is untested (open)
- Existing, referenced: [565] Publish the pi-hub-agent OpenAPI document and guides to Knowledge-Hub (planned)

## Summary
- Shipped: pi-hub-agent 0.6.1 (tag api-v0.6.1, commit eeb8c37), with the history fix from Verify. Live on pi-hub.local at da98f5f since 2026-12-15 11:33 UTC.
- The probe loop records status with no browser open. History returns the newest rows. The rollback point is api-v0.6.0 (commit 626e777).
- Open: the guides are not on Knowledge-Hub until `docs/kh-publish.json` exists; the three debt items are open.
