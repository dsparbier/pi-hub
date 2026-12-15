# Application Use-Case Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_APPLICATION-USE-CASE-DIAGRAM_v0.1 |
| Deliverable | Application Use-Case Diagram (TOGAF content framework) |
| Domain / kind | Application / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows the use cases of each application and the actors that use them.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| src/components/ | UI features |
| agent/app.py | Routes |

## 3. Content

```mermaid
flowchart LR
    Owner(["Owner"]) --> UC1["View services and health"]
    Owner --> UC2["Edit services and layout"]
    Owner --> UC3["View host and container metrics"]
    Owner --> UC4["Start, stop, restart containers"]
    Owner --> UC5["Manage client keys"]
    Owner --> UC6["View audit log"]
    Probe(["Probe (automatic)"]) --> UC7["Record service status"]
    Collector(["Collector (automatic)"]) --> UC8["Record host and container samples"]
```

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-AUC-1 | Whether the owner is the only user is not verified. | Other users would need their own use cases. | Owner to confirm. |

## 5. Not verified

Use cases for users other than the owner.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
