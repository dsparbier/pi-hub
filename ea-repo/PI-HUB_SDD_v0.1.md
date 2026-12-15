# Pi-Hub Software Distribution Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_SDD_v0.1 |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | not recorded |
| Owner | Not verified |
| Author | ea-sdd-create |
| Classification | Internal |
| Notation | Mermaid flowchart; arrows are distribution flows, labelled with how the software moves |

## 1. Purpose and scope

Shows how the Pi-Hub software is distributed: the repository, the build on the Pi, the images and the containers they run on the Pi-Hub host.

The diagram covers 2 locations, 4 software artifacts, 3 distribution flows, and 2 findings. Not covered: the internal structure of the software (see the SED) and the sibling services except where they share a host.

## 2. Method and sources

Locations and artifacts come from a live check of the Pi-Hub host (containers, images, volumes, mounts, ports) and from the repository. Each flow was traced to the command or the file that moves the software.

| Reference | What it supports |
|---|---|
| docker-compose.yml, docker-compose.pi.yml | Build and runtime definitions |
| Live check of pi-hub.local, read-only (docker ps, inspect, git status) | Containers, images, networks, ports |

## 3. Locations

| ID | Location | Kind | What is there | Verified |
|---|---|---|---|---|
| L-DEVBOX | Development machine (git repository) | Source | Source, tests and the release tags | git remote and tags |
| L-PI | Pi-Hub host (pi-hub.local, /opt/docker/pi-hub) | Physical host | Git checkout of main, compose files, .env, the running containers | live check |

## 4. Software distribution diagram

Each location with the software artifacts it holds, and the flows that move software between them.

```mermaid
flowchart LR
    subgraph L_DEVBOX["Development machine (git repository)"]
    end
    subgraph L_PI["Pi-Hub host (pi-hub.local, /opt/docker/pi-hub)"]
    end
    L_DEVBOX -- "git push, then git pull --ff-only on the Pi (deploy-pi-hub)" --> L_PI
    A_SRC -- "docker compose up -d --build (Dockerfile, multi-stage)" --> A_CONSOLE
    A_SRC -- "docker compose up -d --build (agent/Dockerfile)" --> A_AGENT
```

## 5. Runtime on the production host

What runs on the production host, and how each runtime part reaches the software it uses.

```mermaid
flowchart TB
    subgraph H_PI["Pi-Hub host"]
        N_CONSOLE["pi-hub (console)"]
        N_AGENT["pi-hub-agent"]
    end
    N_CONSOLE -- "/agent/ (HTTP)" --> N_AGENT
```

## 6. Software artifacts

Each artifact: what it is, which form it takes (source, image, configuration, data or host access), where it is, and how it is kept.

| ID | Artifact | Form | Where | Version or identity | Tracked in git | Verified |
|---|---|---|---|---|---|---|
| A-SRC | pi-hub source (main) | Git checkout | L-PI /opt/docker/pi-hub | commit c320525 at the last deploy | Yes, git | live check |
| A-ENV | Runtime secrets file (.env) | File, not in git | L-PI /opt/docker/pi-hub | Key names only; values not recorded | No (ignored) | names checked on deploy |
| A-CONSOLE | pi-hub console image | Container image built on the Pi | L-PI (container pi-hub) | pi-hub-pi-hub | Built from Dockerfile | live check |
| A-AGENT | pi-hub-agent image | Container image built on the Pi | L-PI (container pi-hub-agent) | pi-hub-pi-hub-agent | Built from agent/Dockerfile | live check |

## 7. Distribution flows

How each piece of software gets from where it is made to where it runs, and what checks the move.

| ID | From | To | How | Check | Verified |
|---|---|---|---|---|---|
| FL-1 | Development machine (git repository) | Pi-Hub host (pi-hub.local, /opt/docker/pi-hub) | git push, then git pull --ff-only on the Pi (deploy-pi-hub) | Pi checkout clean and on main | deploy-pi-hub skill; live check |
| FL-2 | A-SRC | A-CONSOLE | docker compose up -d --build (Dockerfile, multi-stage) | Health of container pi-hub | docker-compose.yml |
| FL-3 | A-SRC | A-AGENT | docker compose up -d --build (agent/Dockerfile) | Health of container pi-hub-agent | docker-compose.yml |

## 8. Exposure and ports

| Service | Port (host) | Bound to | Who reaches it | Authentication |
|---|---|---|---|---|
| pi-hub console | 31106 | 0.0.0.0 | LAN browsers | Browser sends no key |
| pi-hub-agent | none published (8080 inside the network) | not published | Console nginx only | Agent keys held by nginx |

## 9. Findings and decisions

Each finding was verified on the host or in the repository. Each names the decision needed. Nothing here changes the host.

| ID | Finding | Decision needed |
|---|---|---|
| F-SDD-1 | The Pi checkout's own git state is not recorded in this document; it changes at each deploy. |  |
| F-SDD-2 | The owner of .env is not recorded. Key values are not documented here by design. | Owner: confirm who holds the .env backup. |

## 10. Change log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1 | 2026-12-15 | Generated from source. | ea-sdd-create |

## Review and approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Author | ea-sdd-create | Generated | 2026-12-15 |
| Reviewer | [pending] | [pending] | [pending] |
| Approver | Not verified | [pending] | [pending] |

---

_Based on: The Open Group, TOGAF Standard, Architecture Content (2022), section 3.6.5 Phase C, Software Distribution Diagram (PDF page 67, printed page 57)._
