# Application Migration Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_APPLICATION-MIGRATION-DIAGRAM_v0.1 |
| Deliverable | Application Migration Diagram (TOGAF content framework) |
| Domain / kind | Application / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows how applications and their data are moved from the current state to the target state.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| agent/config.py | SQL_HUB_URL fallback |
| Deployment record feature-155 (2026-12-15) | SQL-Hub live on the Pi |

## 3. Content

```mermaid
flowchart LR
    S1["Local SQLite (development)"] --> S2["SQL-Hub on the Pi (current)"]
    S2 --> T1["Target: Not verified"]
```

The current state is SQL-Hub on the Pi. No target state is recorded.

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-AMG-1 | No target state is recorded. | Migration planning cannot go further. | Owner: decide the target. |

## 5. Not verified

Target state and dates.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
