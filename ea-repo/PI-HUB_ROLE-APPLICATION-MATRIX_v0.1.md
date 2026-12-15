# Role/Application Matrix v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_ROLE-APPLICATION-MATRIX_v0.1 |
| Deliverable | Role/Application Matrix (TOGAF content framework) |
| Domain / kind | Application / matrix |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows which roles use each application and what access each role has.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| docker-compose.yml | AGENT_READ_KEY and AGENT_ADMIN_KEY |
| agent/client_keys.py | Managed client keys and tiers |
| nginx/templates/default.conf.template | Keys added by nginx |

## 3. Content

| Role (rows) | pi-hub console | pi-hub-agent |
|---|---|---|
| Dashboard owner (browser) | Use. No key held in the browser. | Reached only through the console. |
| Read key (AGENT_READ_KEY) | Held by nginx | Read endpoints |
| Admin key (AGENT_ADMIN_KEY) | Held by nginx | Container actions, key management, tasks |
| Managed client key | Not used | Tier and rate limit set per key (agent/client_keys.py) |

The tier list for managed client keys is Not verified.

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-RAM-1 | The tiers of managed client keys are not listed in the repository. | Permissions for each tier are not verified. | Owner: confirm the tiers. |

## 5. Not verified

Who holds the keys, outside the Pi. The tiers of managed client keys.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
