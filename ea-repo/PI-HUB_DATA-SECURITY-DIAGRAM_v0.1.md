# Data Security Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_DATA-SECURITY-DIAGRAM_v0.1 |
| Deliverable | Data Security Diagram (TOGAF content framework) |
| Domain / kind | Data / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows how the sensitive data in the Pi-Hub is protected.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| agent/client_keys.py | Client keys are stored as a hash |
| agent/audit.py | redact_env |
| docker-compose.yml | Keys and token from .env |
| nginx/templates/default.conf.template | Keys added by nginx |

## 3. Content

| Data | Sensitivity | Protection | Where |
|---|---|---|---|
| Managed client key | Confidential | Stored as a hash only; last four characters kept | agent_client_keys |
| AGENT_READ_KEY, AGENT_ADMIN_KEY | Confidential | Environment file; not in the browser | .env on the Pi |
| SQL_HUB_API_KEY | Confidential | Environment file | .env on the Pi |
| PI_HUB_LOG_TOKEN | Confidential | Environment file; streaming off | .env on the Pi |
| Audit params | Internal, may contain values | redact_env in agent/audit.py | audit_log |
| Browser config | Internal | None beyond the browser's site data | localStorage |

```mermaid
flowchart LR
    Browser["Browser (no keys)"] --> Nginx["Console nginx (holds keys)"]
    Nginx --> Agent["pi-hub-agent (checks key)"]
    Agent --> Hash["agent_client_keys (hash only)"]
```

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-SEC-1 | Whether every audit call passes its values through redact_env is not verified. | An unredacted value could be stored in audit_log. | Owner to confirm the redaction rule. |
| F-SEC-2 | Client keys have no retention rule beyond explicit deletion. | A revoked key stays in the table. | Owner: set a rule or keep for audit. |

## 5. Not verified

Whether audit parameters can hold secrets in practice. The access control of the Pi host itself.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
