# Pi-Hub Solution Concept Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_SCD_v0.1 |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | not recorded |
| Owner | Not verified |
| Author | ea-scd-create |
| Classification | Internal |
| Notation | TOGAF solution concept (pencil sketch); Mermaid flowcharts |

## 1. Purpose and engagement

Pencil sketch of the Pi-Hub solution: what it is for, the constraints it works within, and the building blocks that meet them. Drawn from the repository and the fleet rules. The stakeholders are not recorded in code, so they are listed as Not verified.

## 2. Objectives

| ID | Objective |
|---|---|
| O-1 | Give one view of the fleet's services: links, status and health. |
| O-2 | Show host and container metrics for the Pi-Hub host. |
| O-3 | Allow container actions and key management only through authorised paths. |

## 3. Requirements

| ID | Requirement | Serves |
|---|---|---|
| R-1 | Reachable on the LAN at port 31106. | O-1 |
| R-2 | Store agent data in SQL-Hub when it is configured. | O-2 |
| R-3 | Keep all agent keys in the console nginx, not in the browser. | O-3 |

## 4. Constraints

| ID | Constraint | Source |
|---|---|---|
| K-1 | Each hub is self-contained and HTTP-only; no shared Docker network with other projects. | ~/projects/CLAUDE.md |
| K-2 | The agent is reached only through the console's /agent/ path. | docker-compose.yml |
| K-3 | Single Raspberry Pi host. | CLAUDE.md |

## 5. Stakeholders and actors

| Stakeholder | Role in this solution | Interest |
|---|---|---|
| Owner (Not verified) | Uses and maintains the dashboard | Fleet status |

## 6. Context diagram

The solution as one box, the actors who use it, and the systems it depends on. Read it as the boundary of the engagement.

```mermaid
flowchart LR
    S["Pi-Hub dashboard"]
    A_USER(["Owner"])
    E_FLEET["Fleet services"]
    E_SQLHUB["SQL-Hub"]
    E_DOCKER["Docker engine"]
    A_USER -- "views and acts" --> S
    S -- "links and health checks" --> E_FLEET
    S -- "stores agent data" --> E_SQLHUB
    S -- "container status" --> E_DOCKER
```

## 7. Solution concept diagram

The building blocks the solution is expected to need, grouped by function. Each block is a pencil-sketch answer to an objective, not a design. Detail is deferred to the Phase B-D models.

```mermaid
flowchart TB
    subgraph G_UI["Console"]
        B_UI["React dashboard"]
        B_NGINX["Nginx ingress"]
    end
    subgraph G_AG["Agent"]
        B_AGENT["pi-hub-agent"]
        B_STORE["SQL-Hub store"]
    end
    B_UI -- "HTTP" --> B_NGINX
    B_NGINX -- "/agent/" --> B_AGENT
    B_AGENT -- "HTTP" --> B_STORE
```

### 7.1 Building blocks

| ID | Building block | Group | What it does | Serves |
|---|---|---|---|---|
| B-UI | React dashboard | G-UI | Shows services and widgets | O-1 |
| B-NGINX | Nginx ingress | G-UI | Holds keys and routes /agent/ | O-3 |
| B-AGENT | pi-hub-agent | G-AG | Metrics, probes, audit | O-2 |
| B-STORE | SQL-Hub store | G-AG | Agent tables | O-2 |

## 8. Work areas to investigate

Each item is a place where the solution is not yet known well enough to model. Each names the question that the next architecture phase must answer.

| ID | Work area | Question to answer | Tracked in |
|---|---|---|---|
| W-1 | Log streaming | When should the log ingest be turned on? | DEV-Hub [544] and [552] |

## 9. Assumptions and risks

| Type | Statement | Impact if wrong |
|---|---|---|
| Risk | The Pi host is a single point of failure. | Dashboard and agent are down with the host. |

## 10. Sources

| Reference | What it supports |
|---|---|
| .claude/CLAUDE.md | Purpose, stack, fleet rules |
| docker-compose.yml | Building blocks |
| ~/projects/CLAUDE.md | Fleet constraints (HTTP-only, SQL-Hub default, DEV-Hub tracking) |

## 11. Change log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1 | 2026-12-15 | Generated from source. | ea-scd-create |

## Review and approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Author | ea-scd-create | Generated | 2026-12-15 |
| Reviewer | [pending] | [pending] | [pending] |
| Approver | Not verified | [pending] | [pending] |

---

_The TOGAF text on which this artifact is based: The Open Group, TOGAF Standard, Architecture Content (2022), section 3.6.2 Phase A, 'Solution Concept Diagram' (printed page 42)._
