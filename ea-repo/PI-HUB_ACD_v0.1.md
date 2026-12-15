# Pi-Hub Application Communication Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_ACD_v0.1 |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | not recorded |
| Owner | Not verified |
| Author | ea-acd-create |
| Classification | Internal |
| Notation | Mermaid flowchart; solid = direct call, dotted = logical (in-process or same host) |

## 1. Purpose and scope

Shows the Pi-Hub applications, the external systems they call, and the interfaces between them, for the Pi-Hub host.

The diagram covers 2 application components, 7 external systems and actors, and 8 interfaces. 1 interfaces are in-process or on the same host and are drawn dotted.
Not covered: the internal design of each component, and the data each interface carries in full (see the LDD and DEC).

## 2. Method and sources

Components come from the containers and the modules that run in them. Each interface was traced to the code that makes the call, and the file is cited in the register.

| Reference | What it supports |
|---|---|
| docker-compose.yml | Services, ports, mounts, environment |
| nginx/templates/default.conf.template | Ingress routes /agent/ and /svc/* |
| agent/probes.py, agent/probe_targets.json | Service probes |
| agent/sql_hub_client.py | SQL-Hub storage client |
| agent/dev_hub_stream.py | Optional log ingest (off by default) |

## 3. Application communication overview

Components grouped by the deployment unit they run in, with external systems and actors. Each arrow is an interface, labelled with its ID (section 6).

```mermaid
flowchart LR
    subgraph DU_CONSOLE["pi-hub console (nginx container)"]
        C_CONSOLE["pi-hub console (React static bundle, nginx)"]
    end
    subgraph DU_AGENT["pi-hub-agent container"]
        C_AGENT["pi-hub-agent (FastAPI)"]
    end
    X_BROWSER(["Browser user"])
    X_DOCKER["Docker engine (host socket)"]
    X_HOSTFS["Host root filesystem (read-only mount)"]
    X_SQLHUB["SQL-Hub (pi-hub-agent.db)"]
    X_PROBES["Fleet services probed by the agent"]
    X_SERVICES["Fleet service admin endpoints (via /svc/)"]
    X_INGEST["Pi-Hub log ingest (off by default)"]
    X_BROWSER -->|"I-1 HTTP (port 31106)"| C_CONSOLE
    C_CONSOLE -->|"I-2 HTTP (/agent/)"| C_AGENT
    C_CONSOLE -->|"I-3 HTTP (/svc/*)"| X_SERVICES
    C_AGENT -->|"I-4 Unix socket (read-only mount)"| X_DOCKER
    C_AGENT -->|"I-5 Local file read"| X_HOSTFS
    C_AGENT -->|"I-6 HTTP (sql-hub port 1234)"| X_SQLHUB
    C_AGENT -->|"I-7 HTTP (aiohttp)"| X_PROBES
    C_AGENT -.->|"I-8 WebSocket (ws/wss)"| X_INGEST
```

## 4. Application components

| ID | Component | Deployment unit | Responsibility | Verified in |
|---|---|---|---|---|
| C-CONSOLE | pi-hub console (React static bundle, nginx) | DU-CONSOLE | Serves the dashboard, holds the agent and service keys, and proxies /agent/ and /svc/*. | docker-compose.yml; nginx template |
| C-AGENT | pi-hub-agent (FastAPI) | DU-AGENT | Collects host and container metrics, runs service probes, keeps the audit log, and serves the agent API. | docker-compose.yml; agent/app.py |

## 5. Business services

Each application service is a business service that the components support. An application is associated with a service only where the code shows it.

| ID | Business service | Supported by | Note |
|---|---|---|---|
| S-AGENT | Agent API | C-AGENT | Reached through /agent/ only; no published port. |

```mermaid
flowchart TB
    S_AGENT(["Agent API"])
    C_CONSOLE["pi-hub console (React static bundle, nginx)"]
    C_AGENT["pi-hub-agent (FastAPI)"]
    C_AGENT --> S_AGENT
```

## 6. Interface register

Each interface: who calls whom, the protocol, how the caller is authenticated, and the code that makes the call.

| ID | From | To | Protocol | Authentication | Data (entities) | Kind | Verified in |
|---|---|---|---|---|---|---|---|
| I-1 | Browser user | pi-hub console (React static bundle, nginx) | HTTP (port 31106) | Browser sends no key; nginx adds it | dashboard pages | direct | docker-compose.yml |
| I-2 | pi-hub console (React static bundle, nginx) | pi-hub-agent (FastAPI) | HTTP (/agent/) | Agent key added by nginx | metrics, container actions, keys, tasks | direct | nginx template line 51 |
| I-3 | pi-hub console (React static bundle, nginx) | Fleet service admin endpoints (via /svc/) | HTTP (/svc/*) | Service key added by nginx | health, config | direct | nginx template lines 75-150 |
| I-4 | pi-hub-agent (FastAPI) | Docker engine (host socket) | Unix socket (read-only mount) | Socket group | container list, inspect, stats, logs | direct | docker-compose.yml volumes |
| I-5 | pi-hub-agent (FastAPI) | Host root filesystem (read-only mount) | Local file read | Read-only mount | disk usage, net counters, thermal | direct | docker-compose.yml volumes |
| I-6 | pi-hub-agent (FastAPI) | SQL-Hub (pi-hub-agent.db) | HTTP (sql-hub port 1234) | SQL_HUB_API_KEY | all agent tables | direct | agent/sql_hub_client.py; compose environment |
| I-7 | pi-hub-agent (FastAPI) | Fleet services probed by the agent | HTTP (aiohttp) | None | status code and latency | direct | agent/probes.py |
| I-8 | pi-hub-agent (FastAPI) | Pi-Hub log ingest (off by default) | WebSocket (ws/wss) | PI_HUB_LOG_TOKEN from .env | WARNING and above | logical | agent/dev_hub_stream.py; streaming off by default |

## 7. Interface to data mapping

Which logical data entities (from the LDD) each interface reads or writes. An interface that touches no entity is marked so.

| Interface | Protocol | Data entities |
|---|---|---|
| I-1 | HTTP (port 31106) | dashboard pages |
| I-2 | HTTP (/agent/) | metrics, container actions, keys, tasks |
| I-3 | HTTP (/svc/*) | health, config |
| I-4 | Unix socket (read-only mount) | container list, inspect, stats, logs |
| I-5 | Local file read | disk usage, net counters, thermal |
| I-6 | HTTP (sql-hub port 1234) | all agent tables |
| I-7 | HTTP (aiohttp) | status code and latency |
| I-8 | WebSocket (ws/wss) | WARNING and above |

## 8. Findings and decisions

Each finding was verified in code. Each names the decision needed. Nothing here changes the code.

| ID | Finding | Decision needed |
|---|---|---|
| F-ACD-1 | The agent has no published port. Its only ingress is the console nginx. |  |
| F-ACD-2 | Log streaming (I-8) is not active until the ingest is live. | Owner: decide when streaming is turned on. |

## 9. Change log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1 | 2026-12-15 | Generated from source. | ea-acd-create |

## Review and approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Author | ea-acd-create | Generated | 2026-12-15 |
| Reviewer | [pending] | [pending] | [pending] |
| Approver | Not verified | [pending] | [pending] |

---

_Based on: The Open Group, TOGAF Standard, Architecture Content (2022), section 3.6.5 Phase C, Application Communication Diagram (PDF page 65)._
