# Application/Function Matrix v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_APPLICATION-FUNCTION-MATRIX_v0.1 |
| Deliverable | Application/Function Matrix (TOGAF content framework) |
| Domain / kind | Application / matrix |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows which functions each application supports.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| agent/app.py | Routers |
| src/components/ (24 components) | Console features |

## 3. Content

| Function (rows) | pi-hub console | pi-hub-agent |
|---|---|---|
| Show services and widgets | Yes (Dashboard, ServiceCard, WidgetPanel) | No |
| Edit services, groups, layout | Yes (ManageServices, EditLayout, WidgetEditor) | No |
| Show logs | Yes (LogViewer) | No |
| Host metrics | Yes (via /agent/) | Yes (routes_host.py, collector.py) |
| Container view and control | Yes (via /agent/) | Yes (routes_containers_ro.py, routes_containers_ctl.py) |
| Images | Via /agent/ | Yes (routes_images.py) |
| Exec terminal | Via /agent/ | Yes (routes_exec.py) |
| Keys and audit | Via /agent/ | Yes (routes_keys.py, audit.py) |
| Service probes | Health panel | Yes (probes.py, routes_services.py) |
| Log streaming | Viewer only | Yes, off (routes_dev_hub_stream.py) |

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-AFM-1 | Console functions reached through /agent/ are listed by route, not by each call. | The mapping may be incomplete. | None. |

## 5. Not verified

Functions that are not in code, such as manual processes.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
