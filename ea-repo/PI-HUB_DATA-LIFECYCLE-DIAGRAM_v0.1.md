# Data Lifecycle Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_DATA-LIFECYCLE-DIAGRAM_v0.1 |
| Deliverable | Data Lifecycle Diagram (TOGAF content framework) |
| Domain / kind | Data / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows each data entity from creation to deletion, with its retention rule.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| agent/collector.py _run_retention (lines 152-190) | Retention rules |
| docker-compose.yml | RAW_RETENTION_HOURS, ROLLUP_RETENTION_DAYS, PROBE_RETENTION_DAYS |

## 3. Content

```mermaid
flowchart LR
    Create["Created: collector or probe"] --> Raw["Raw sample: kept 48 h"]
    Raw --> Rollup["Hourly rollup: kept 90 d"]
    Raw --> Deleted1["Deleted by retention"]
    Probe["Probe result: kept 14 d"] --> Deleted2["Deleted by retention"]
    Audit["Audit record: kept 365 d, newest rows always kept"] --> Deleted3["Deleted by retention"]
    Key["Client key: until deleted by id"] --> Deleted4["Deleted on request"]
```

| Entity | Created by | Kept for | Removed by |
|---|---|---|---|
| Host and container samples | collector.py | 48 h | _run_retention |
| Rollups | collector.py | 90 days | _run_retention |
| Service probes | probes.py | 14 days | _run_retention |
| Audit records | audit.py | 365 days (newest AUDIT_MAX_ROWS always kept) | _run_retention |
| Client keys | client_keys.py | No rule | Explicit delete by id |
| Agent settings | db.py | No rule | None |

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-LCY-1 | Client keys have no retention rule. | Revoked keys remain indefinitely. | Owner: set the rule. |
| F-LCY-2 | Browser configuration lives until the site data is cleared. | No server copy exists to restore. | Owner: accept or add export. |

## 5. Not verified

Retention outside the code, such as backups on the Pi.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
