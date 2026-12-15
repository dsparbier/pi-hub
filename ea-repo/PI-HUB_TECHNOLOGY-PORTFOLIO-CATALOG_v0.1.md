# Technology Portfolio Catalog v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_TECHNOLOGY-PORTFOLIO-CATALOG_v0.1 |
| Deliverable | Technology Portfolio Catalog (TOGAF content framework) |
| Domain / kind | Technology / catalog |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Lists the technology in use by the Pi-Hub, with the version each one is pinned to.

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

| ID | Technology | Version | Used by | Source |
|---|---|---|---|---|
| T-01 | Docker Engine and Compose | Not verified | Both containers | docker-compose.yml |
| T-02 | Python | 3.12 (python:3.12-slim-bookworm) | pi-hub-agent | agent/Dockerfile |
| T-03 | FastAPI | 0.115.6 | pi-hub-agent | agent/requirements.txt |
| T-04 | uvicorn | 0.34.0 | pi-hub-agent | agent/requirements.txt |
| T-05 | aiodocker | 0.24.0 | pi-hub-agent | agent/requirements.txt |
| T-06 | psutil | 6.1.1 | pi-hub-agent | agent/requirements.txt |
| T-07 | aiohttp | 3.14.3 | pi-hub-agent (probes, SQL-Hub) | agent/requirements.txt |
| T-08 | websockets | 13.1 | pi-hub-agent (log stream) | agent/requirements.txt |
| T-09 | Node.js | 20 (node:20-alpine) | Build of the console | Dockerfile |
| T-10 | nginx | 1.27-alpine | Console runtime | Dockerfile |
| T-11 | React | 18.3 | Console | package.json |
| T-12 | Vite | 5.4 | Console build | package.json |
| T-13 | SQLite | Not verified | Local fallback store | agent/db.py |
| T-14 | SQL-Hub | 2.14.5 (image) | Store on the Pi | Live check |

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-TPC-1 | Docker Engine and Compose versions are not recorded. | Upgrades cannot be checked against this document. | Owner: record the versions at the next deploy. |
| F-TPC-2 | The SQLite version is not recorded. | Same as above. | Owner: record it. |

## 5. Not verified

Operating system of the Pi and the Docker version.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
