# Application/Technology Matrix v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_APPLICATION-TECHNOLOGY-MATRIX_v0.1 |
| Deliverable | Application/Technology Matrix (TOGAF content framework) |
| Domain / kind | Technology / matrix |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows which technology each application uses.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| Dockerfile, agent/Dockerfile | Base images |
| agent/requirements.txt, package.json | Libraries |

## 3. Content

| Technology (rows) | pi-hub console | pi-hub-agent |
|---|---|---|
| Docker | Yes | Yes |
| nginx 1.27 | Yes (runtime) | No |
| Node 20 | Yes (build) | No |
| React 18.3, Vite 5.4 | Yes | No |
| Python 3.12 | No | Yes |
| FastAPI, uvicorn | No | Yes |
| aiodocker, psutil, aiohttp, websockets | No | Yes |
| SQL-Hub | No | Yes (store) |
| SQLite | No | Yes (local fallback only) |

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-ATM-1 | The use of Docker by the console is limited to hosting. | None. | None. |

## 5. Not verified

Test tooling versions.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
