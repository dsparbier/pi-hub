# Application Portfolio Catalog v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_APPLICATION-PORTFOLIO-CATALOG_v0.1 |
| Deliverable | Application Portfolio Catalog (TOGAF content framework) |
| Domain / kind | Application / catalog |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Lists the applications of the Pi-Hub and the fleet services they depend on, with their owner project.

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

| ID | Application | Type | Runs on | Owner project | Status | Source |
|---|---|---|---|---|---|---|
| APP-01 | pi-hub console | React static bundle served by nginx 1.27-alpine | Pi-Hub host, container pi-hub | pi-hub | Live (1.9.1) | package.json, src/version.js |
| APP-02 | pi-hub-agent | FastAPI backend, Python 3.12 | Pi-Hub host, container pi-hub-agent | pi-hub | Live | agent/app.py, docker-compose.yml |
| APP-03 | SQL-Hub (store) | Service | Pi-Hub host, port 1234 | sql-hub | Live (image 2.14.5) | Live check |
| APP-04 | DEV-Hub | Service (probed and proxied) | Pi-Hub host, port 38103 | dev-hub | Live | docker-compose.yml, live check |
| APP-05 | Other fleet services (ai-hub, fin-hub, invest-hub, knowledge-hub, tool-hub) | Services (probed and proxied) | Pi-Hub host | their own projects | Live | docker-compose.yml |

APP-03 to APP-05 belong to other projects. They are listed as dependencies only.

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-APC-1 | The owner of each application is recorded as its project, not as a person. | Ownership of the people is not verified. | Owner: name the business owner. |
| F-APC-2 | The status of each application is taken from the live check and the version files. | It changes at each deploy. | Refresh at each release. |

## 5. Not verified

Business criticality, the user population, and the licence of each application.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
