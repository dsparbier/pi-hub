# PI-HUB Entity Relationship Diagram v0.1

| Field | Value |
|---|---|
| Document | PI-HUB_EntityRelationshipDiagram_v0.1 |
| Project | Pi-Hub (`pi-hub`) |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |
| Diagram notation | Mermaid `erDiagram` (crow's foot) |

## 1. Purpose and scope

Pi-Hub is a self-hosted dashboard on a Raspberry Pi. Its pi-hub-agent backend stores host and container metrics, rollups, service probe history, client API key records and an audit log. This model covers the agent's tables as declared in agent/db.py. Per-user UI settings are in the browser's localStorage and are not in this model.

Covers 8 tables, 0 declared foreign keys and 0 logical references that are not enforced by the database. It describes the logical model. Where the physical store differs (see section 3), the table layout is the same.

Out of scope: physical layout (indexes, file sizes, volumes), non-relational stores, and the internals of the database services themselves.

## 2. Method and sources

Generated from the project source by `ea-erd-create` (`erd_from_schema.py`). Tables come from `CREATE TABLE IF NOT EXISTS` statements. Columns added later come from column-migration lists and `ALTER TABLE` statements. Foreign keys come from `REFERENCES` clauses and `FOREIGN KEY` constraints. Test code is excluded.

Source files:

- `agent/db.py`

Limits: SQLite declares the foreign keys, so the diagram shows what the schema enforces. Cross-table links that are only held as IDs in JSON columns or in an external system do not appear as relationships; they are listed in section 8.

## 3. Data stores and placement

| Store | Holds | Tables |
|---|---|---|
| SQL-Hub database pi-hub-agent.db (sql-hub.pi-hub.local:1234) | All agent tables, when SQL_HUB_URL is set. This is the Pi's configuration since the feature-145 deploy (2026-12-15). | `host_samples`, `container_samples`, `rollup_host_1h`, `rollup_container_1h`, `audit_log`, `agent_client_keys`, `meta`, `service_probes` |
| Local SQLite file (AGENT_DB_PATH) | The same tables, used when SQL_HUB_URL is not set (development and tests). | `host_samples`, `container_samples`, `rollup_host_1h`, `rollup_container_1h`, `audit_log`, `agent_client_keys`, `meta`, `service_probes` |

The same DDL (agent/db.py _SCHEMA) is applied to both stores. SCHEMA_VERSION is 2, kept in the meta table.

## 4. Overview diagram

All entities with their keys. Columns are shown in full in the domain diagrams (section 5).

```mermaid
erDiagram
    agent_client_keys {
        TEXT id PK
        TEXT key_hash UK
    }
    audit_log {
        INTEGER id PK
    }
    container_samples {
        INTEGER ts PK
        TEXT cid PK
    }
    host_samples {
        INTEGER ts PK
    }
    meta {
        TEXT k PK
    }
    rollup_container_1h {
        INTEGER ts PK
        TEXT cid PK
    }
    rollup_host_1h {
        INTEGER ts PK
    }
    service_probes {
        TEXT _no_keys_
    }
```

## 5. Domain diagrams

### 5.1 Host metrics

Samples of host CPU, memory, disk, network, temperature and uptime, and their hourly rollups.

```mermaid
erDiagram
    host_samples {
        INTEGER ts PK
        REAL cpu_pct
        TEXT cpu_pct_percore
        REAL load1
        REAL load5
        REAL load15
        INTEGER mem_total
        INTEGER mem_used
        INTEGER mem_avail
        REAL mem_pct
        INTEGER swap_total
        INTEGER swap_used
        REAL swap_pct
        INTEGER disk_total
        INTEGER disk_used
        REAL disk_pct
        TEXT disk_extra
        INTEGER net_rx_bytes
        INTEGER net_tx_bytes
        REAL net_rx_rate
        REAL net_tx_rate
        INTEGER disk_read_bytes
        INTEGER disk_write_bytes
        REAL disk_read_rate
        REAL disk_write_rate
        REAL temp_c
        INTEGER uptime_s
    }
    rollup_host_1h {
        INTEGER ts PK
        REAL cpu_pct_avg
        REAL cpu_pct_max
        REAL load1_avg
        REAL load1_max
        REAL mem_pct_avg
        REAL mem_pct_max
        REAL swap_pct_avg
        REAL disk_pct_avg
        REAL disk_pct_max
        REAL net_rx_rate_avg
        REAL net_rx_rate_max
        REAL net_tx_rate_avg
        REAL net_tx_rate_max
        REAL disk_read_rate_avg
        REAL disk_write_rate_avg
        REAL temp_c_avg
        REAL temp_c_max
        INTEGER sample_count
    }
```

### 5.2 Container metrics

Per-container samples and hourly rollups, keyed by container id.

```mermaid
erDiagram
    container_samples {
        INTEGER ts PK
        TEXT cid PK
        TEXT name
        TEXT state
        REAL cpu_pct
        INTEGER mem_used
        INTEGER mem_limit
        REAL mem_pct
        INTEGER net_rx_bytes
        INTEGER net_tx_bytes
        REAL net_rx_rate
        REAL net_tx_rate
        INTEGER blk_read
        INTEGER blk_write
        INTEGER pids
        INTEGER restart_count
        TEXT health
    }
    rollup_container_1h {
        INTEGER ts PK
        TEXT cid PK
        TEXT name
        REAL cpu_pct_avg
        REAL cpu_pct_max
        REAL mem_pct_avg
        REAL mem_pct_max
        INTEGER mem_used_avg
        REAL net_rx_rate_avg
        REAL net_tx_rate_avg
        INTEGER sample_count
    }
```

### 5.3 Service probes

Results of the server-side probes of each registered service (status, latency, HTTP status).

```mermaid
erDiagram
    service_probes {
        INTEGER ts
        TEXT service_id
        TEXT status
        INTEGER latency_ms
        INTEGER http_status
    }
```

### 5.4 Access and audit

Managed client API keys (hash only) and the audit trail of agent actions.

```mermaid
erDiagram
    agent_client_keys {
        TEXT id PK
        TEXT name
        TEXT tier
        TEXT key_hash UK
        TEXT last4
        INTEGER rate_per_min
        TEXT status
        TEXT created_at
        TEXT revoke_at
        TEXT revoked_at
        TEXT last_used_at
    }
    audit_log {
        INTEGER id PK
        INTEGER ts
        TEXT actor
        TEXT client_ip
        TEXT action
        TEXT target
        TEXT params
        TEXT result
        TEXT detail
        INTEGER duration_ms
    }
```

### 5.5 Agent metadata

Key-value settings kept by the agent, such as the schema version.

```mermaid
erDiagram
    meta {
        TEXT k PK
        TEXT v
    }
```

## 6. Entity dictionary

### Host metrics

#### `host_samples`

Defined in `agent/db.py` (line 40).

Primary key: `ts`.

| Column | Type | Null | Key | Default | Notes |
|---|---|---|---|---|---|
| `ts` | INTEGER | NULL | PK |  |  |
| `cpu_pct` | REAL | NULL |  |  |  |
| `cpu_pct_percore` | TEXT | NULL |  |  |  |
| `load1` | REAL | NULL |  |  |  |
| `load5` | REAL | NULL |  |  |  |
| `load15` | REAL | NULL |  |  |  |
| `mem_total` | INTEGER | NULL |  |  |  |
| `mem_used` | INTEGER | NULL |  |  |  |
| `mem_avail` | INTEGER | NULL |  |  |  |
| `mem_pct` | REAL | NULL |  |  |  |
| `swap_total` | INTEGER | NULL |  |  |  |
| `swap_used` | INTEGER | NULL |  |  |  |
| `swap_pct` | REAL | NULL |  |  |  |
| `disk_total` | INTEGER | NULL |  |  |  |
| `disk_used` | INTEGER | NULL |  |  |  |
| `disk_pct` | REAL | NULL |  |  |  |
| `disk_extra` | TEXT | NULL |  |  |  |
| `net_rx_bytes` | INTEGER | NULL |  |  |  |
| `net_tx_bytes` | INTEGER | NULL |  |  |  |
| `net_rx_rate` | REAL | NULL |  |  |  |
| `net_tx_rate` | REAL | NULL |  |  |  |
| `disk_read_bytes` | INTEGER | NULL |  |  |  |
| `disk_write_bytes` | INTEGER | NULL |  |  |  |
| `disk_read_rate` | REAL | NULL |  |  |  |
| `disk_write_rate` | REAL | NULL |  |  |  |
| `temp_c` | REAL | NULL |  |  |  |
| `uptime_s` | INTEGER | NULL |  |  |  |

#### `rollup_host_1h`

Defined in `agent/db.py` (line 64).

Primary key: `ts`.

| Column | Type | Null | Key | Default | Notes |
|---|---|---|---|---|---|
| `ts` | INTEGER | NULL | PK |  |  |
| `cpu_pct_avg` | REAL | NULL |  |  |  |
| `cpu_pct_max` | REAL | NULL |  |  |  |
| `load1_avg` | REAL | NULL |  |  |  |
| `load1_max` | REAL | NULL |  |  |  |
| `mem_pct_avg` | REAL | NULL |  |  |  |
| `mem_pct_max` | REAL | NULL |  |  |  |
| `swap_pct_avg` | REAL | NULL |  |  |  |
| `disk_pct_avg` | REAL | NULL |  |  |  |
| `disk_pct_max` | REAL | NULL |  |  |  |
| `net_rx_rate_avg` | REAL | NULL |  |  |  |
| `net_rx_rate_max` | REAL | NULL |  |  |  |
| `net_tx_rate_avg` | REAL | NULL |  |  |  |
| `net_tx_rate_max` | REAL | NULL |  |  |  |
| `disk_read_rate_avg` | REAL | NULL |  |  |  |
| `disk_write_rate_avg` | REAL | NULL |  |  |  |
| `temp_c_avg` | REAL | NULL |  |  |  |
| `temp_c_max` | REAL | NULL |  |  |  |
| `sample_count` | INTEGER | NULL |  |  |  |

### Container metrics

#### `container_samples`

Primary key is (ts, cid). An index on (cid, ts) supports per-container history. Defined in `agent/db.py` (line 53).

Primary key: `ts`, `cid`.

| Column | Type | Null | Key | Default | Notes |
|---|---|---|---|---|---|
| `ts` | INTEGER | NOT NULL | PK |  |  |
| `cid` | TEXT | NOT NULL | PK |  |  |
| `name` | TEXT | NOT NULL |  |  |  |
| `state` | TEXT | NULL |  |  |  |
| `cpu_pct` | REAL | NULL |  |  |  |
| `mem_used` | INTEGER | NULL |  |  |  |
| `mem_limit` | INTEGER | NULL |  |  |  |
| `mem_pct` | REAL | NULL |  |  |  |
| `net_rx_bytes` | INTEGER | NULL |  |  |  |
| `net_tx_bytes` | INTEGER | NULL |  |  |  |
| `net_rx_rate` | REAL | NULL |  |  |  |
| `net_tx_rate` | REAL | NULL |  |  |  |
| `blk_read` | INTEGER | NULL |  |  |  |
| `blk_write` | INTEGER | NULL |  |  |  |
| `pids` | INTEGER | NULL |  |  |  |
| `restart_count` | INTEGER | NULL |  |  |  |
| `health` | TEXT | NULL |  |  |  |

#### `rollup_container_1h`

Primary key is (ts, cid). cid matches container_samples.cid, but no foreign key is declared. Defined in `agent/db.py` (line 74).

Primary key: `ts`, `cid`.

| Column | Type | Null | Key | Default | Notes |
|---|---|---|---|---|---|
| `ts` | INTEGER | NOT NULL | PK |  |  |
| `cid` | TEXT | NOT NULL | PK |  |  |
| `name` | TEXT | NULL |  |  |  |
| `cpu_pct_avg` | REAL | NULL |  |  |  |
| `cpu_pct_max` | REAL | NULL |  |  |  |
| `mem_pct_avg` | REAL | NULL |  |  |  |
| `mem_pct_max` | REAL | NULL |  |  |  |
| `mem_used_avg` | INTEGER | NULL |  |  |  |
| `net_rx_rate_avg` | REAL | NULL |  |  |  |
| `net_tx_rate_avg` | REAL | NULL |  |  |  |
| `sample_count` | INTEGER | NULL |  |  |  |

### Service probes

#### `service_probes`

No primary key is declared. Rows are appended per probe. Index on (service_id, ts). Defined in `agent/db.py` (line 104).

Primary key: none declared.

| Column | Type | Null | Key | Default | Notes |
|---|---|---|---|---|---|
| `ts` | INTEGER | NOT NULL |  |  |  |
| `service_id` | TEXT | NOT NULL |  |  |  |
| `status` | TEXT | NOT NULL |  |  |  |
| `latency_ms` | INTEGER | NULL |  |  |  |
| `http_status` | INTEGER | NULL |  |  |  |

### Access and audit

#### `agent_client_keys`

Defined in `agent/db.py` (line 90).

Primary key: `id`.

| Column | Type | Null | Key | Default | Notes |
|---|---|---|---|---|---|
| `id` | TEXT | NULL | PK |  |  |
| `name` | TEXT | NOT NULL |  |  |  |
| `tier` | TEXT | NOT NULL |  |  |  |
| `key_hash` | TEXT | NOT NULL | UK |  |  |
| `last4` | TEXT | NOT NULL |  |  |  |
| `rate_per_min` | INTEGER | NOT NULL |  |  |  |
| `status` | TEXT | NOT NULL |  |  |  |
| `created_at` | TEXT | NOT NULL |  |  |  |
| `revoke_at` | TEXT | NULL |  |  |  |
| `revoked_at` | TEXT | NULL |  |  |  |
| `last_used_at` | TEXT | NULL |  |  |  |

#### `audit_log`

Defined in `agent/db.py` (line 81).

Primary key: `id`.

| Column | Type | Null | Key | Default | Notes |
|---|---|---|---|---|---|
| `id` | INTEGER | NULL | PK |  |  |
| `ts` | INTEGER | NOT NULL |  |  |  |
| `actor` | TEXT | NULL |  |  |  |
| `client_ip` | TEXT | NULL |  |  |  |
| `action` | TEXT | NOT NULL |  |  |  |
| `target` | TEXT | NULL |  |  |  |
| `params` | TEXT | NULL |  |  |  |
| `result` | TEXT | NULL |  |  |  |
| `detail` | TEXT | NULL |  |  |  |
| `duration_ms` | INTEGER | NULL |  |  |  |

### Agent metadata

#### `meta`

Key-value store: k is the primary key, v the value. Defined in `agent/db.py` (line 103).

Primary key: `k`.

| Column | Type | Null | Key | Default | Notes |
|---|---|---|---|---|---|
| `k` | TEXT | NULL | PK |  |  |
| `v` | TEXT | NULL |  |  |  |

## 7. Relationship register

Each row is a declared foreign key. Cardinality reads parent to child: a parent has zero or more children; a child has exactly one parent when the key is NOT NULL, and zero or one when it is nullable.

| # | Parent | Child | Child column | Cardinality | Required | ON DELETE |
|---|---|---|---|---|---|---|

## 8. Logical references (not enforced)

A column that holds the ID of another table without a declared foreign key. The database does not check these, so an orphan row is possible. Treat them as relationships when reading the model.

None found.

## 9. Sensitive columns

Columns whose name suggests a secret, token, key or hash. Classify them and check how they are stored before release.

None found.

## 10. Validation findings

- tables with no primary key: service_probes
- container_samples and rollup_container_1h both hold cid with no declared foreign key. Nothing in the schema stops an orphan row. Decision needed: accept this (the agent writes both) or add a declared constraint.
- service_probes has no primary key and no declared retention in the schema. Retention is applied in code (PROBE_RETENTION_DAYS). Decision needed: confirm the retention setting for the Pi.

## 11. Change log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1 | 2026-12-15 | Generated from source at 2b6e781. | ea-erd-create |

## Review and approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Author | ea-erd-create | Generated | 2026-12-15 |
| Reviewer | [pending] | [pending] | [pending] |
| Approver | Not verified | [pending] | [pending] |

## Appendix A. Column migrations

None.

## Appendix B. Glossary

- **PK**: primary key. **FK**: foreign key (declared). **UK**: unique key.
- **Logical reference**: an ID column with no declared foreign key (section 8).
- **Domain**: a group of tables that serve one area of the product (section 5).

