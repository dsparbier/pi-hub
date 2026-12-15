# Platform Decomposition Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_PLATFORM-DECOMPOSITION-DIAGRAM_v0.1 |
| Deliverable | Platform Decomposition Diagram (TOGAF content framework) |
| Domain / kind | Technology / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Breaks the platform of the Pi-Hub into its layers.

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
flowchart TB
    Host["Raspberry Pi host (Linux, arm64 per requirements comment)"] --> Engine["Docker Engine"]
    Engine --> NetDef["Network pi-hub_default"]
    Engine --> C1["Container pi-hub (nginx)"]
    Engine --> C2["Container pi-hub-agent (Python 3.12)"]
    C2 --> Sock["Docker socket (ro)"]
    C2 --> Root["Host root mount (ro)"]
```

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-PDC-1 | The Pi model and OS are not verified. | The platform is described by role only. | Owner to confirm the hardware and OS. |

## 5. Not verified

Hardware model and OS of the Pi.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
