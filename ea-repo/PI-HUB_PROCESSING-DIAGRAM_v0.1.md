# Processing Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_PROCESSING-DIAGRAM_v0.1 |
| Deliverable | Processing Diagram (TOGAF content framework) |
| Domain / kind | Technology / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows the processing that runs in the Pi-Hub, and what triggers each step.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| agent/collector.py | Sampling loop and retention |
| agent/probes.py | Probe loop |
| docker-compose.yml | Intervals |

## 3. Content

```mermaid
flowchart LR
    T1["Timer: host sample every 15 s"] --> P1["Collector: host sample"]
    T2["Timer: container sample every 30 s"] --> P2["Collector: container sample"]
    T3["Timer: probe every 60 s"] --> P3["Probes: fleet check"]
    T4["Rollup pass (interval Not verified)"] --> P4["Rollups"]
    T5["Retention pass"] --> P5["Delete expired rows"]
```

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-PRC-1 | The timers are set by environment variables with defaults. | Values may differ on the Pi. | None. |

## 5. Not verified

Processing triggered by requests.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
