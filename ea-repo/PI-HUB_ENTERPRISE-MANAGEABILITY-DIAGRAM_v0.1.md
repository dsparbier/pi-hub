# Enterprise Manageability Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_ENTERPRISE-MANAGEABILITY-DIAGRAM_v0.1 |
| Deliverable | Enterprise Manageability Diagram (TOGAF content framework) |
| Domain / kind | Application / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows how the Pi-Hub is managed and monitored in operation.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| docker-compose.yml | Healthchecks, restart policies |
| agent/probes.py | Service probes |
| agent/audit.py | Audit |

## 3. Content

```mermaid
flowchart LR
    Health["Container healthcheck (/health)"] --> Restart["Restart policy: unless-stopped"]
    Probes["Service probes (60 s)"] --> Console["Health panel"]
    Audit["Audit log"] --> Console
    Logs["Log viewer (console)"] --> Console
    Ingest["Log ingest (off)"] -.-> Logs
```

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-EMD-1 | Central log ingest is off. | Logs are not kept centrally. | Owner: decide when to enable. |

## 5. Not verified

External monitoring, such as an uptime tool, outside the Pi.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
