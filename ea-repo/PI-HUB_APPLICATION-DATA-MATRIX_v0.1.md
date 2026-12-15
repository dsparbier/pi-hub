# Application/Data Matrix v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_APPLICATION-DATA-MATRIX_v0.1 |
| Deliverable | Application/Data Matrix (TOGAF content framework) |
| Domain / kind | Application / matrix |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows which application creates or changes each data entity.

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

Rows are the two applications. Columns are the data entities. A cell shows the code that writes the entity.

| Application (rows) | host_samples | container_samples | rollup_host_1h | rollup_container_1h | service_probes | agent_client_keys | audit_log | meta | ph-* browser keys |
|---|---|---|---|---|---|---|---|---|---|
| pi-hub-agent | Write (collector.py) | Write (collector.py) | Write (collector.py rollup) | Write (collector.py rollup) | Write (probes.py) | Write (client_keys.py) | Write (audit.py) | Write (db.py) | No |
| pi-hub console (browser) | No | No | No | No | No | No | No | No | Read and write (useConfig.js, useWidgetConfig.js) |

Reads are not recorded in this matrix. The console reads agent data through the /agent/ API, but the entity each route reads was not traced for each route. That is Not verified.

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-ADM-1 | Reads by the agent routes are not traced to entities. | The matrix shows writes only. | Owner: decide whether a full read matrix is needed. |

## 5. Not verified

Read relationships for each route. Which entities the browser reads from the agent API.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
