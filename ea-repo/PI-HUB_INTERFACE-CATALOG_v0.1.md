# Interface Catalog v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_INTERFACE-CATALOG_v0.1 |
| Deliverable | Interface Catalog (TOGAF content framework) |
| Domain / kind | Application / catalog |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Lists every interface between the Pi-Hub applications and the systems they call.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| ACD PI-HUB_ACD_v0.1.md | Interfaces I-1 to I-8 |
| NCD PI-HUB_NCD_v0.1.md | Links NL-1 to NL-6 |
| nginx/templates/default.conf.template | Routes |

## 3. Content

| ID | From | To | Protocol and port | Authentication | Data | Status |
|---|---|---|---|---|---|---|
| IF-01 | Browser | pi-hub console | HTTP 31106 | None on the page | Dashboard pages | Live |
| IF-02 | pi-hub console | pi-hub-agent | HTTP 8080 via /agent/ | Agent key added by nginx | Metrics, container actions, keys, tasks | Live |
| IF-03 | pi-hub console | Fleet services | HTTP via /svc/* | Service key added by nginx | Health, config | Live |
| IF-04 | pi-hub-agent | Docker engine | Unix socket (read-only mount) | Socket group | Container list, inspect, stats, logs | Live |
| IF-05 | pi-hub-agent | Host filesystem | Local read (read-only mount) | Mount | Disk, network counters, thermal | Live |
| IF-06 | pi-hub-agent | SQL-Hub | HTTP 1234 | SQL_HUB_API_KEY | Agent tables | Live |
| IF-07 | pi-hub-agent | Fleet services probed | HTTP | None | Status code, latency | Live |
| IF-08 | pi-hub-agent | Log ingest | WebSocket | PI_HUB_LOG_TOKEN | WARNING and above | Off |

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-IFC-1 | The data format of each interface is listed by name only. | A schema change would not be caught here. | Owner: decide whether to add API schemas. |
| F-IFC-2 | IF-08 is off until the ingest is live. | No log data crosses it. | Owner: decide when to turn it on. |

## 5. Not verified

The payload schema of each interface, and the rate of each call.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
