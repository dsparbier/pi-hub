# Data Entity/Business Function Matrix v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_DATA-ENTITY-BUSINESS-FUNCTION-MATRIX_v0.1 |
| Deliverable | Data Entity/Business Function Matrix (TOGAF content framework) |
| Domain / kind | Data / matrix |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Relates the data entities of the agent to the business functions they support.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| agent/db.py _SCHEMA | The data entities (8 tables) |
| ea-repo PI-HUB_DEC_v0.1.md | Entity list used as rows |

## 3. Content

The matrix cannot be filled. The repository records no business functions, so there are no columns to relate the entities to.

| Data entity (rows) | Business function (columns) | Relationship |
|---|---|---|
| host_samples | Not verified | Not verified |
| container_samples | Not verified | Not verified |
| rollup_host_1h | Not verified | Not verified |
| rollup_container_1h | Not verified | Not verified |
| service_probes | Not verified | Not verified |
| agent_client_keys | Not verified | Not verified |
| audit_log | Not verified | Not verified |
| meta | Not verified | Not verified |

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-DBF-1 | No business function is recorded for any entity. | The matrix is empty until the owner names the functions. | Owner to list the business functions the dashboard supports. |

## 5. Not verified

All business functions and every cell. Each entity's purpose is recorded in the DEC.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
