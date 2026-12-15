# Environments and Locations Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_ENVIRONMENTS-AND-LOCATIONS-DIAGRAM_v0.1 |
| Deliverable | Environments and Locations Diagram (TOGAF content framework) |
| Domain / kind | Technology / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows the environments in which the Pi-Hub runs, and where each one is.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| docker-compose.yml | Production compose |
| vite.config.js | Dev server port 3030 |
| CLAUDE.md | Pi address |

## 3. Content

```mermaid
flowchart LR
    Dev["Development (dev box): Vite dev server on port 3030, pytest"] --> Git["Git repository on main"]
    Git --> Prod["Production: Pi-Hub host 192.168.68.75 (/opt/docker/pi-hub)"]
    Prod --> Browser["LAN browser (port 31106)"]
```

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-ELD-1 | The dev box name and address are not recorded. | Location is by role only. | Owner: none needed. |

## 5. Not verified

Staging environment (none is recorded).

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
