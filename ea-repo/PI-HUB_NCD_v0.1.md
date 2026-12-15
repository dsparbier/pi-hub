# Pi-Hub Network Communications Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_NCD_v0.1 |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | not recorded |
| Owner | Not verified |
| Author | ea-ncd-create |
| Classification | Internal |
| Notation | Mermaid flowchart; solid = connection, dotted = logical (same host or same process); labels are protocols |

## 1. Purpose and scope

Shows the network connections of the Pi-Hub console and agent: who talks to whom, over which protocol and port, and where the traffic is allowed.

The diagram covers 3 network zones, 3 infrastructure components, and 6 logical connections, with 2 findings. Not covered: the router and the Wi-Fi access point (not inspected), the sibling services internals, and the content of each message (see the ACD for the components and the SDD for the software).

## 2. Method and sources

The Pi-Hub host was checked live: addresses, Docker networks, the containers' networks, extra_hosts and DNS, the published ports, and the reverse-proxy upstreams. Each connection was traced to the code that makes it, and its address was confirmed where the code gives a name.

| Reference | What it supports |
|---|---|
| docker-compose.yml | Networks, ports, extra_hosts, DNS |
| nginx/templates/default.conf.template | Upstreams and routes |
| Live check of pi-hub.local, read-only | Addresses, networks, published ports |
| agent/probes.py, agent/sql_hub_client.py, agent/dev_hub_stream.py | Outbound calls from the agent |

## 3. Network zones and boundaries

| ID | Zone | Address range or boundary | What is inside | Verified |
|---|---|---|---|---|
| Z-LAN | Home LAN (192.168.68.0/24) | 192.168.68.0/24 | Browsers, the Pi-Hub host (192.168.68.75, eth0) | CLAUDE.md, live check |
| Z-DOCKER | Docker network pi-hub_default | Docker bridge (not recorded) | pi-hub, pi-hub-agent | live check |
| Z-HOST | Pi-Hub host services | Host ports | sql-hub 1234, dev-hub 38103, other hub ports | live check |

## 4. Network communications diagram

Each zone with the components it holds, and the logical connections between them.

```mermaid
flowchart LR
    subgraph Z_LAN["Home LAN (192.168.68.0/24)"]
    end
    subgraph Z_DOCKER["Docker network pi-hub_default"]
    end
    subgraph Z_HOST["Pi-Hub host services"]
    end
    Z_LAN -->|"HTTP 31106"| I_CONSOLE
    I_CONSOLE -->|"HTTP 8080 (Docker network)"| I_AGENT
    I_AGENT -->|"HTTP 1234"| Z_HOST
    I_CONSOLE -->|"HTTP (service ports)"| Z_HOST
    I_AGENT -->|"HTTP"| Z_HOST
    I_AGENT -.->|"WebSocket"| Z_HOST
```

## 5. Network infrastructure

| ID | Component | Role in the connections | Address and port | Verified |
|---|---|---|---|---|
| I-PI | Pi-Hub host | Runs all containers | 192.168.68.75 | live check |
| I-CONSOLE | pi-hub console | Ingress on 31106; proxies /agent/ and /svc/* | 0.0.0.0:31106 | docker-compose.yml |
| I-AGENT | pi-hub-agent | Metrics, probes, audit | pi-hub_default network, 8080 (not published) | docker-compose.yml |

## 6. Logical connections

Each connection: the client and the server, the protocol and port, how the caller authenticates, the capacity limits the code sets (timeouts and concurrency), and whether the connection was tested live.

| ID | Client | Server | Protocol and port | Name or path | Authentication | Capacity limit | Status |
|---|---|---|---|---|---|---|---|
| NL-1 | Z-LAN | I-CONSOLE | HTTP 31106 | pi-hub.local:31106 | None on the page; console nginx adds keys | not set | Live |
| NL-2 | I-CONSOLE | I-AGENT | HTTP 8080 (Docker network) | /agent/ | Agent key from nginx | not set | Live |
| NL-3 | I-AGENT | Z-HOST | HTTP 1234 | sql-hub.pi-hub.local:1234 | SQL_HUB_API_KEY | not set | Live |
| NL-4 | I-CONSOLE | Z-HOST | HTTP (service ports) | /svc/* | Service key from nginx | not set | Live |
| NL-5 | I-AGENT | Z-HOST | HTTP | probe_targets.json | None | PROBE_CONCURRENCY=4, timeout 6 s | Live |
| NL-6 | I-AGENT | Z-HOST | WebSocket | PI_HUB_LOG_URL | PI_HUB_LOG_TOKEN | not set | Off (streaming disabled) |

## 7. Addresses and names

| Name | Resolves to | How | Used by |
|---|---|---|---|
| sql-hub.pi-hub.local | 192.168.68.75 (AdGuard rewrite pending) | SSH config alias for the Pi; DNS via AdGuard | pi-hub-agent |

## 8. Exposure

| Service | Port (host) | Bound to | Reached through | Note |
|---|---|---|---|---|
| pi-hub console | 31106 | 0.0.0.0 | Direct | Only published port of Pi-Hub |
| pi-hub-agent | none | not published | Console /agent/ |  |

## 9. Findings and decisions

Each finding was verified on the host or in the code. Each names the decision needed. Nothing here changes the network.

| ID | Finding | Decision needed |
|---|---|---|
| F-NCD-1 | No capacity limit is set on any connection. | Owner: accept, or set limits. |
| F-NCD-2 | The agent's SQL-Hub name is served by the SSH alias, not AdGuard, until the AdGuard rewrite is fixed. | Owner: confirm the AdGuard rewrite. |

## 10. Change log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1 | 2026-12-15 | Generated from source. | ea-ncd-create |

## Review and approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Author | ea-ncd-create | Generated | 2026-12-15 |
| Reviewer | [pending] | [pending] | [pending] |
| Approver | Not verified | [pending] | [pending] |

---

_Based on: The Open Group, TOGAF Standard, Architecture Content (2022), section 3.6.6 Phase D, Network and Communications Diagram (PDF page 71, printed page 61)._
