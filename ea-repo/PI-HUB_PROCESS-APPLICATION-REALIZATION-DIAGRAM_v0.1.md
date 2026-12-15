# Process/Application Realization Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_PROCESS-APPLICATION-REALIZATION-DIAGRAM_v0.1 |
| Deliverable | Process/Application Realization Diagram (TOGAF content framework) |
| Domain / kind | Application / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows which applications realise each operational process.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| agent/collector.py | Sampling and retention |
| agent/probes.py | Probes |
| agent/routes_containers_ctl.py | Container control |

## 3. Content

Business processes are not recorded. The operational processes below are taken from the code.

```mermaid
flowchart LR
    P1["Monitor host and containers"] --> A2["pi-hub-agent"]
    P2["Check fleet services"] --> A2
    P3["Control containers"] --> A2
    P4["Manage client keys"] --> A2
    P5["Show the dashboard"] --> A1["pi-hub console"]
    A1 --> A2
```

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-PAR-1 | No business processes are recorded. | The diagram covers operations only. | Owner: name the business processes. |

## 5. Not verified

Business processes.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
