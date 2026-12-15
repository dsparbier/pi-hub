# Pi-Hub Logical Data Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_LDD_v0.1 |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | not recorded |
| Owner | Not verified |
| Author | ea-ldd-create |
| Classification | Internal |
| Notation | Mermaid erDiagram; solid line = enforced, dotted = logical (not enforced) |

## 1. Purpose and scope

Logical view of the pi-hub-agent data: the entities, their keys and the relationships between them. The physical tables are in the ERD.

The diagram covers 8 logical data entities in 5 logical data components, with 3 relationships: 0 enforced by the database and 3 logical (not enforced). Not covered: the physical storage detail (see the ERD) and the business meaning of each entity (see the DEC).

## 2. Method and sources

Entities and their attributes come from the table definitions and the code that writes them. Each relationship was traced to the code that sets the key, and its file is cited in the register.

| Reference | What it supports |
|---|---|
| agent/db.py _SCHEMA (SCHEMA_VERSION 2) | Tables, keys and indexes |
| agent/collector.py | Rollups and retention |

## 3. Overview logical data diagram

Every logical data entity with its identity, and every relationship. Dotted lines are logical references: the key is held by one entity and pointed to by another, but the database does not enforce it.

```mermaid
erDiagram
    host_samples["Host metric sample"] {
    }
    container_samples["Container metric sample"] {
    }
    rollup_host_1h["Host hourly rollup"] {
    }
    rollup_container_1h["Container hourly rollup"] {
    }
    service_probes["Service probe result"] {
    }
    agent_client_keys["Managed client key"] {
    }
    audit_log["Audit record"] {
    }
    meta["Agent setting"] {
    }
    host_samples ||..o{ rollup_host_1h : "summarised as hourly rollup"
    container_samples ||..o{ rollup_container_1h : "summarised by container and hour"
    agent_client_keys |o..o{ audit_log : "actor (named in the audit record)"
```

## 4. Logical data components

| ID | Logical data component | Entities | Purpose |
|---|---|---|---|
| LDC-HOST | Host telemetry | Host metric sample, Host hourly rollup | Host CPU, memory and temperature, raw and hourly. |
| LDC-CONTAINER | Container telemetry | Container metric sample, Container hourly rollup | Container state and resource use, raw and hourly. |
| LDC-HEALTH | Service health | Service probe result | Server-side probe results. |
| LDC-ACCESS | Access and audit | Managed client key, Audit record | Client keys and audited actions. |
| LDC-SETTINGS | Agent settings | Agent setting | Schema version and maintenance times. |

## 5. Component diagrams

One diagram per logical data component, with every attribute. Entities from other components appear as plain boxes where a relationship reaches them.

### 5.1 Host telemetry (LDC-HOST)

Both entities are written by the collector.

```mermaid
erDiagram
    host_samples["Host metric sample"] {
    }
    rollup_host_1h["Host hourly rollup"] {
    }
    host_samples ||..o{ rollup_host_1h : "summarised as hourly rollup"
```

### 5.2 Container telemetry (LDC-CONTAINER)

Joined by cid.

```mermaid
erDiagram
    container_samples["Container metric sample"] {
    }
    rollup_container_1h["Container hourly rollup"] {
    }
    container_samples ||..o{ rollup_container_1h : "summarised by container and hour"
```

### 5.3 Service health (LDC-HEALTH)

No relationships in the store.

```mermaid
erDiagram
    service_probes["Service probe result"] {
    }
```

### 5.4 Access and audit (LDC-ACCESS)

Relationship R-3 is not verified.

```mermaid
erDiagram
    agent_client_keys["Managed client key"] {
    }
    audit_log["Audit record"] {
    }
    agent_client_keys |o..o{ audit_log : "actor (named in the audit record)"
```

### 5.5 Agent settings (LDC-SETTINGS)



```mermaid
erDiagram
    meta["Agent setting"] {
    }
```

## 6. Relationship register

Each relationship: the parent and child, the cardinality (child side, then parent side), whether the database enforces it, and the code that sets the key.

| ID | Parent | Child | Key (child) | Cardinality | Enforced | Set in code | Note |
|---|---|---|---|---|---|---|---|
| R-1 | Host metric sample | Host hourly rollup | summarised as hourly rollup | required to many | No (logical) | agent/collector.py rollup (hour bucket) | Rollup is built by time bucket, not by a declared key. |
| R-2 | Container metric sample | Container hourly rollup | summarised by container and hour | required to many | No (logical) | agent/collector.py rollup (cid and hour) | Joined by cid and hour, not by a declared key. |
| R-3 | Managed client key | Audit record | actor (named in the audit record) | optional to many | No (logical) | Not verified | Whether actor holds a client key id or a name is not verified in code. |

## 7. Keys and identity

Each entity's identity and the attributes that others use to find it. A key used by another entity but not enforced is a logical key.

| Entity | Identity | Keys used by other entities (logical) | Notes |
|---|---|---|---|
| Host metric sample | ts (primary key) | ts | Declared PRIMARY KEY in agent/db.py _SCHEMA. |
| Container metric sample | (ts, cid) (primary key) | cid; ts | cid has an index cs_cid_ts. No foreign key to any container table; cid is a Docker container id. |
| Host hourly rollup | ts (primary key) | ts (start of the hour) | Built from host_samples by collector.py rollup. |
| Container hourly rollup | (ts, cid) (primary key) | cid; ts | Built from container_samples; joined by cid and hour. |
| Service probe result | none declared | service_id; ts | No primary key. Index on service_id and ts. service_id names a service in the browser registry, not a table. |
| Managed client key | id (primary key); key_hash UNIQUE | key_hash; last4 | The key itself is not stored, only its hash. |
| Audit record | id (AUTOINCREMENT) | ts | actor is free text. No foreign key to agent_client_keys is declared. |
| Agent setting | k (primary key) | k | Key-value store; no relationships. |

## 8. Findings and decisions

Each finding was verified in code. Each names the decision needed. Nothing here changes the code.

| ID | Finding | Decision needed |
|---|---|---|
| F-LDD-1 | service_probes has no primary key, and its service_id has no declared target. |  |
| F-LDD-2 | The audit actor-to-key relationship (R-3) is not verified in code. | Owner to confirm what actor holds. |

## 9. Change log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1 | 2026-12-15 | Generated from source. | ea-ldd-create |

## Review and approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Author | ea-ldd-create | Generated | 2026-12-15 |
| Reviewer | [pending] | [pending] | [pending] |
| Approver | Not verified | [pending] | [pending] |

---

_Based on: The Open Group, TOGAF Standard, Architecture Content (2022), section 3.6.4 Phase C, Logical Data Diagram (PDF page 61, printed page 51)._
