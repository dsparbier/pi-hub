# Networked Computing/Hardware Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_NETWORKED-COMPUTING-HARDWARE-DIAGRAM_v0.1 |
| Deliverable | Networked Computing/Hardware Diagram (TOGAF content framework) |
| Domain / kind | Technology / diagram |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Shows the computing hardware and the network that connects it.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| CLAUDE.md | Addresses of the Pi |
| docker-compose.yml | DNS servers |

## 3. Content

```mermaid
flowchart LR
    Router["LAN (192.168.68.0/24)"] --> Pi["Pi-Hub host 192.168.68.75 (eth0)"]
    Router --> Wifi["Pi-Hub host 192.168.68.115 (WiFi, not used by new config)"]
    Pi --> DNS["DNS: 192.168.68.75, 1.1.1.1, 8.8.8.8"]
```

The hardware model and the router are Not verified.

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-NHC-1 | Hardware model and router are not recorded. | The diagram shows addresses only. | Owner to confirm. |

## 5. Not verified

Hardware specification.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
