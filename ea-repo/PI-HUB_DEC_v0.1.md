# Pi-Hub Data Entity Catalog v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_DEC_v0.1 |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | not recorded |
| Owner | Not verified |
| Author | ea-dec-create |
| Classification | Internal |
| Notation | TOGAF Data Entity/Data Component catalog; tables, one row per entity |

## 1. Purpose and scope

None recorded.

The catalogue covers 9 data entities, grouped into 6 logical data components. Not covered: data held only in the browser, in transit between services, and the content of applets outside Tool-Hub.

## 2. Method and sources

Entities were taken from the table definitions and the code that reads and writes them, then grouped by function. The physical mapping and retention come from the code, not from the schema alone.

None recorded.

## 3. Data entity catalogue

One row per data entity. The entity is named in business terms; the physical table is in section 6.

| ID | Data entity | Description | Data component | Classification | Owner |
|---|---|---|---|---|---|
| E-HOST-SAMPLE | Host metric sample | One sample of host CPU, memory, swap, disk, network, disk I/O, temperature and uptime. | DC-HOST | Internal | Not verified |
| E-HOST-ROLLUP | Host hourly rollup | Hourly average and maximum of the host samples. | DC-HOST | Internal | Not verified |
| E-CONTAINER-SAMPLE | Container metric sample | One sample of a container's state, CPU, memory, network, block I/O, PIDs, restarts and health. | DC-CONTAINER | Internal | Not verified |
| E-CONTAINER-ROLLUP | Container hourly rollup | Hourly average and maximum of a container's samples. | DC-CONTAINER | Internal | Not verified |
| E-PROBE | Service probe result | Status, latency and HTTP status of one server-side probe of a registered service. | DC-HEALTH | Internal | Not verified |
| E-CLIENT-KEY | Managed client key | A client API key issued by the agent: name, tier, rate limit, status, and a hash of the key. | DC-ACCESS | Confidential | Not verified |
| E-AUDIT | Audit record | One record per audited agent action: the actor, the caller address, the action, its target and its result. | DC-ACCESS | Internal | Not verified |
| E-AGENT-META | Agent setting | Key-value settings the agent keeps: schema version and the last rollup and prune times. | DC-SETTINGS | Internal | Not verified |
| E-BROWSER-CONFIG | Dashboard configuration (browser) | The user's services, groups, widgets, theme, accent, sidebar and collapsed-group settings, kept in the browser. | DC-BROWSER | Internal | Not verified |

## 4. Logical data components

A logical data component groups the entities that are created, read and changed together.

| ID | Logical data component | Entities | Purpose |
|---|---|---|---|
| DC-HOST | Host telemetry | E-HOST-SAMPLE, E-HOST-ROLLUP |  |
| DC-CONTAINER | Container telemetry | E-CONTAINER-SAMPLE, E-CONTAINER-ROLLUP |  |
| DC-HEALTH | Service health | E-PROBE |  |
| DC-ACCESS | Access and audit | E-CLIENT-KEY, E-AUDIT |  |
| DC-SETTINGS | Agent settings | E-AGENT-META |  |
| DC-BROWSER | Dashboard configuration | E-BROWSER-CONFIG |  |

## 5. Entity structure

The key attributes of each entity, as the code declares them. Columns that hold secrets are named, never valued.

| Data entity | Key attributes | Identity | Relationships (logical) |
|---|---|---|---|
| Host metric sample | ['ts', 'cpu_pct', 'mem_pct', 'disk_pct', 'net_rx_bytes', 'net_tx_bytes', 'temp_c', 'uptime_s'] | ts | ['Summarised by Host hourly rollup'] |
| Host hourly rollup | ['ts', 'cpu_pct_avg', 'cpu_pct_max', 'mem_pct_avg', 'mem_pct_max', 'temp_c_avg', 'sample_count'] | ts | ['Built from Host metric sample'] |
| Container metric sample | ['ts', 'cid', 'name', 'state', 'cpu_pct', 'mem_pct', 'restart_count', 'health'] | (ts, cid) | ['Summarised by Container hourly rollup'] |
| Container hourly rollup | ['ts', 'cid', 'name', 'cpu_pct_avg', 'mem_pct_avg', 'sample_count'] | (ts, cid) | ['Built from Container metric sample'] |
| Service probe result | ['ts', 'service_id', 'status', 'latency_ms', 'http_status'] | none declared | ['Refers to a service by service_id (the services registry, not a table)'] |
| Managed client key | ['id', 'name', 'tier', 'key_hash', 'last4', 'rate_per_min', 'status', 'created_at', 'revoked_at', 'last_used_at'] | id; key_hash unique | ['Named in Audit record'] |
| Audit record | ['id', 'ts', 'actor', 'client_ip', 'action', 'target', 'params', 'result', 'duration_ms'] | id | ['Names a Managed client key by actor'] |
| Agent setting | ['k', 'v'] | k | [] |
| Dashboard configuration (browser) | ['ph-services', 'ph-groups', 'ph-config', 'ph-widgets', 'ph-theme', 'ph-accent', 'ph-sidebar-open', 'ph-collapsed-groups'] | localStorage key | [] |

## 6. Physical mapping

Where each entity is physically held. The default store is SQL-Hub. A local SQLite file is the fallback.

| Data entity | Physical table(s) | Store | Written by |
|---|---|---|---|
| Host metric sample | host_samples | SQL-Hub pi-hub-agent.db (or local SQLite) | agent/collector.py (INSERT OR REPLACE) |
| Host hourly rollup | rollup_host_1h | SQL-Hub pi-hub-agent.db (or local SQLite) | agent/collector.py _rollup_host (INSERT OR REPLACE) |
| Container metric sample | container_samples | SQL-Hub pi-hub-agent.db (or local SQLite) | agent/collector.py (INSERT OR REPLACE) |
| Container hourly rollup | rollup_container_1h | SQL-Hub pi-hub-agent.db (or local SQLite) | agent/collector.py _rollup_containers (INSERT OR REPLACE) |
| Service probe result | service_probes | SQL-Hub pi-hub-agent.db (or local SQLite) | agent/probes.py insert_results |
| Managed client key | agent_client_keys | SQL-Hub pi-hub-agent.db (or local SQLite) | agent/client_keys.py (insert) |
| Audit record | audit_log | SQL-Hub pi-hub-agent.db (or local SQLite) | agent/audit.py record |
| Agent setting | meta | SQL-Hub pi-hub-agent.db (or local SQLite) | agent/db.py (schema version, set_meta) |
| Dashboard configuration (browser) | none (file-based) | Browser localStorage (no server copy) | src/hooks/useConfig.js, useWidgetConfig.js, useTheme.js |

## 7. Classification

Classification follows the TOGAF Application/Data matrix categories: master, reference, transactional, content and historical data.

| Classification | Count | Data entities |
|---|---|---|
| Confidential | 1 | Managed client key |
| Internal | 8 | Host metric sample, Host hourly rollup, Container metric sample, Container hourly rollup, Service probe result, Audit record, Agent setting, Dashboard configuration (browser) |

## 8. Sensitivity

Sensitivity is the handling level of the data. Restricted data holds a secret, a hash of one, or a credential; it is never shown in full.

| Data entity | Sensitivity | Basis |
|---|---|---|
| Host metric sample | None | Operational metrics only. |
| Host hourly rollup | None | Aggregated operational metrics. |
| Container metric sample | None | Operational metrics and container names. |
| Container hourly rollup | None | Aggregated operational metrics. |
| Service probe result | None | Reachability and latency only; no response bodies are stored. |
| Managed client key | Hash and last four characters only | The key itself is never stored. key_hash is a one-way hash; last4 identifies the key. |
| Audit record | Caller address and free-text parameters | params is free text. agent/audit.py has redact_env for environment values. Whether every caller uses it is not verified. |
| Agent setting | None | Schema version and timestamps. |
| Dashboard configuration (browser) | None | Layout and display settings only. Service URLs are the user's own. |

## 9. Retention and lifecycle

What the code does to each entity over time. Where there is no deletion path, that is stated; it is a finding, not an assumption.

| Data entity | Retention in code | Removed by |
|---|---|---|
| Host metric sample | Raw rows older than RAW_RETENTION_HOURS (48 h) are deleted by agent/collector.py _run_retention. | agent/collector.py _run_retention |
| Host hourly rollup | Rows older than ROLLUP_RETENTION_DAYS (90 days) are deleted by _run_retention. | agent/collector.py _run_retention |
| Container metric sample | Rows older than RAW_RETENTION_HOURS (48 h) are deleted. Rows of a container with no sample in that window are removed as churn (collector.py _run_retention). | agent/collector.py _run_retention |
| Container hourly rollup | Rows older than ROLLUP_RETENTION_DAYS (90 days) are deleted. | agent/collector.py _run_retention |
| Service probe result | Rows older than PROBE_RETENTION_DAYS (14 days) are deleted (collector.py _run_retention). | agent/collector.py _run_retention |
| Managed client key | No retention rule. A revoked key stays until it is deleted by id (client_keys.py delete). | agent/client_keys.py delete (by id, on request) |
| Audit record | Rows older than 365 days are deleted, but the newest AUDIT_MAX_ROWS rows are always kept (collector.py _run_retention). | agent/collector.py _run_retention |
| Agent setting | No retention rule. Values are overwritten in place. | none |
| Dashboard configuration (browser) | Until the browser's site data is cleared. | The browser (site data) |

## 10. Findings and decisions

Each finding was verified in code. Each states the decision needed. Nothing here changes the code.

| ID | Finding | Decision needed |
|---|---|---|
| F-DEC-1 | Managed client keys have no retention rule. A revoked key stays in agent_client_keys until someone deletes it by id. | set a rule for revoked keys, or keep them for audit. |
| F-DEC-2 | The audit params field is free text. Whether every caller passes its values through redact_env is not verified. | confirm the redaction rule for new actions. |
| F-DEC-3 | Dashboard configuration exists only in the browser. It is not backed up by the Pi. | accept this, or export settings. |

## 11. Change log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1 | 2026-12-15 | Generated from source. | ea-dec-create |

## Review and approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Author | ea-dec-create | Generated | 2026-12-15 |
| Data steward | Not verified | [pending] | [pending] |
| Approver | Not verified | [pending] | [pending] |

---

_Based on: The Open Group, TOGAF Standard, Architecture Content (2022), section 3.6.4 Phase C, Data Entity/Data Component Catalog (PDF page 59, printed page 49)._
