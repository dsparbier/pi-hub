# Data Migration Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_DATA-MIGRATION-DIAGRAM_v0.1 |
| Deliverable | Data Migration Diagram (TOGAF content framework) |
| Domain / kind | Data / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows how data moved between stores, and the schema version steps.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| agent/db.py | SCHEMA_VERSION = 2; meta write |
| docs/AGENT.md (SQL-Hub section) | Storage decision |
| Deployment record feature-155 (2026-12-15) | SQL-Hub keys set on the Pi |

## 3. Content

```mermaid
flowchart LR
    Local["Local SQLite (AGENT_DB_PATH)"] -.->|"not migrated: Not verified"| SQLHub["SQL-Hub pi-hub-agent.db"]
    SQLHub --> Current["Current: agent writes to SQL-Hub when SQL_HUB_URL is set"]
```

The agent records the schema version as 2 in the meta table. No step-by-step migration code is in the repository. The move to SQL-Hub on the Pi went live on 2026-12-15 with the feature-155 deploy. Whether data from an earlier local SQLite file was carried over is Not verified.

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-MIG-1 | No migration code exists; the schema version is recorded but not used to change tables. | A schema change would need a manual step. | Owner: decide the migration rule before the next schema change. |
| F-MIG-2 | Whether the earlier local SQLite data was copied to SQL-Hub is not verified. | History before the move may be missing. | Owner to confirm. |

## 5. Not verified

Any data carried over from the earlier local file.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
