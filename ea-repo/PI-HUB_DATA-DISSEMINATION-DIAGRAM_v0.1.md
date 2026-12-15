# Data Dissemination Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_DATA-DISSEMINATION-DIAGRAM_v0.1 |
| Deliverable | Data Dissemination Diagram (TOGAF content framework) |
| Domain / kind | Data / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows how data moves from where it is collected to where it is read.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| docker-compose.yml | Services, ports, mounts, environment |
| agent/db.py _SCHEMA | Tables, keys, indexes |
| agent/collector.py | Writers, rollups, retention |
| nginx/templates/default.conf.template | Routes /agent/ and /svc/* |
| agent/probes.py, agent/probe_targets.json | Service probes |
| agent/sql_hub_client.py | SQL-Hub storage |
| agent/client_keys.py, agent/audit.py | Keys and audit |
| agent/requirements.txt, Dockerfile, package.json, Dockerfile (root) | Technology and versions |
| Live check of pi-hub.local (read-only, Dec 2026) | Running containers, ports, networks |

## 3. Content

```mermaid
flowchart LR
    Host["Host root filesystem"] --> Agent["pi-hub-agent"]
    Docker["Docker engine socket"] --> Agent
    Probes["Fleet services probed"] --> Agent
    Agent --> SQLHub["SQL-Hub pi-hub-agent.db"]
    Agent --> Console["pi-hub console (/agent/)"]
    Console --> Browser["Browser"]
    Agent -.-> Ingest["Log ingest (off)"]
```

Data leaves the Pi only to SQL-Hub on the LAN, and to the browser through the console. Log ingest is off, so it carries no data.

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-DIS-1 | The log ingest path (dashed) is off. It is shown for completeness only. | No data leaves through it today. | Owner: decide when streaming is turned on. |

## 5. Not verified

Any export or backup of the data. Only SQL-Hub holds the stored history.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
