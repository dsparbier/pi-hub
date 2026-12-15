# Conceptual Data Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_CONCEPTUAL-DATA-DIAGRAM_v0.1 |
| Deliverable | Conceptual Data Diagram (TOGAF content framework) |
| Domain / kind | Data / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows the main data concepts of the Pi-Hub at a conceptual level, before physical design.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| DEC PI-HUB_DEC_v0.1.md | Entity list |
| LDD PI-HUB_LDD_v0.1.md | Relationships |

## 3. Content

```mermaid
flowchart LR
    Host["Host"] --> HostSample["Host metric sample"]
    Host --> HostRollup["Host hourly rollup"]
    Container["Container"] --> ContSample["Container metric sample"]
    Container --> ContRollup["Container hourly rollup"]
    Service["Fleet service"] --> Probe["Service probe result"]
    Client["Client key holder"] --> Key["Managed client key"]
    Key --> Audit["Audit record"]
    Settings["Dashboard configuration"] -.-> Browser["Browser only"]
```

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-CDD-1 | The conceptual model has no owner or business concepts recorded. | Concepts are taken from the physical model, not from the business. | Owner to confirm the concepts. |

## 5. Not verified

The business concepts behind the Pi-Hub. The fleet services are named as the registry in the browser, not as stored entities.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
