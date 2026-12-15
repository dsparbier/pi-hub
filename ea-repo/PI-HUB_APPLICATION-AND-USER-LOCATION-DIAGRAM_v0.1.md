# Application and User Location Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_APPLICATION-AND-USER-LOCATION-DIAGRAM_v0.1 |
| Deliverable | Application and User Location Diagram (TOGAF content framework) |
| Domain / kind | Application / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows where the users and the applications are located.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| docker-compose.yml | Port 31106 bound to 0.0.0.0 |
| CLAUDE.md | LAN address of the Pi |

## 3. Content

```mermaid
flowchart LR
    User["Owner's browser (LAN)"] --> Console["pi-hub console (Pi-Hub host, port 31106)"]
    Console --> Agent["pi-hub-agent (Pi-Hub host, internal)"]
    Agent --> SQLHub["SQL-Hub (Pi-Hub host, port 1234)"]
```

The user location is the LAN. Remote access outside the LAN is Not verified.

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-AUL-1 | Remote access from outside the LAN is not recorded. | The location of users outside the LAN is unknown. | Owner to confirm. |

## 5. Not verified

Any access from outside the LAN, and the users' devices.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
