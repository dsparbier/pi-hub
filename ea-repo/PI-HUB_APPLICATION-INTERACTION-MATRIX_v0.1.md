# Application Interaction Matrix v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_APPLICATION-INTERACTION-MATRIX_v0.1 |
| Deliverable | Application Interaction Matrix (TOGAF content framework) |
| Domain / kind | Application / matrix |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows which applications call which others.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| ACD PI-HUB_ACD_v0.1.md | Interfaces |

## 3. Content

| Caller (rows) \ Called (columns) | pi-hub console | pi-hub-agent | SQL-Hub | Fleet services | Docker engine |
|---|---|---|---|---|---|
| Browser | Yes (IF-01) | No | No | No | No |
| pi-hub console | No | Yes (IF-02) | No | Yes (IF-03) | No |
| pi-hub-agent | No | No | Yes (IF-06) | Yes (IF-07) | Yes (IF-04) |

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-AIM-1 | The fleet services called by the browser directly (services.js) are not in this matrix. | The browser-side calls are not traced here. | Owner: decide whether to include them. |

## 5. Not verified

Calls made by the browser to fleet services directly.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
