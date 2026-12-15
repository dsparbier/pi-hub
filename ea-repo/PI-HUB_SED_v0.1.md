# Pi-Hub Software Engineering Diagram v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_SED_v0.1 |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | not recorded |
| Owner | Not verified |
| Author | ea-sed-create |
| Classification | Internal |
| Notation | Mermaid flowchart; solid arrow = import at module load; labels are import counts |

## 1. Purpose and scope

Shows the development view of the pi-hub-agent backend: its modules, grouped by layer, and the module-load imports between them. Used to assess the impact of a change.

The diagram covers 30 packages, 88 module-load dependencies between them, 0 two-way cycles, and 2 development operations.
Not covered: the runtime topology (see the ACD), the data (see the LDD and DEC), and the internal design of each function.

## 2. Method and sources

Dependencies come from parsing each Python file with the abstract syntax tree and counting the imports of other src packages at module level. Imports inside a function are counted separately (lazy) and are not drawn, so a cycle is reported only where it exists at load time.

| Reference | What it supports |
|---|---|
| agent/*.py (ast scan of top-level and function-level imports) | Dependencies and counts |
| agent/app.py | Route wiring |
| agent/tests/ | Tests |

## 3. Package dependency diagram

Packages grouped by layer. An arrow means one package imports another at module load; the label is the number of such imports.

```mermaid
flowchart LR
    subgraph Entry["Entry"]
        P_app["app"]
    end
    subgraph Data["Data"]
        P_audit["audit"]
        P_client_keys["client_keys"]
        P_db["db"]
        P_downsample["downsample"]
        P_sql_hub_client["sql_hub_client"]
    end
    subgraph Security["Security"]
        P_auth["auth"]
        P_rate_limit["rate_limit"]
    end
    subgraph Services["Services"]
        P_collector["collector"]
        P_dev_hub_settings["dev_hub_settings"]
        P_dev_hub_stream["dev_hub_stream"]
        P_probes["probes"]
        P_recreate["recreate"]
        P_stubs["stubs"]
        P_tasks["tasks"]
    end
    subgraph Config["Config"]
        P_config["config"]
    end
    subgraph Platform["Platform"]
        P_container_metrics["container_metrics"]
        P_deps["deps"]
        P_docker_client["docker_client"]
        P_host_metrics["host_metrics"]
    end
    subgraph Routes["Routes"]
        P_routes_containers_ctl["routes_containers_ctl"]
        P_routes_containers_ro["routes_containers_ro"]
        P_routes_dev_hub_stream["routes_dev_hub_stream"]
        P_routes_exec["routes_exec"]
        P_routes_health["routes_health"]
        P_routes_host["routes_host"]
        P_routes_images["routes_images"]
        P_routes_keys["routes_keys"]
        P_routes_services["routes_services"]
        P_routes_tasks["routes_tasks"]
    end
    P_app -- "1" --> P_collector
    P_app -- "1" --> P_config
    P_app -- "1" --> P_db
    P_app -- "1" --> P_docker_client
    P_app -- "1" --> P_routes_containers_ctl
    P_app -- "1" --> P_routes_containers_ro
    P_app -- "1" --> P_routes_dev_hub_stream
    P_app -- "1" --> P_routes_exec
    P_app -- "1" --> P_routes_health
    P_app -- "1" --> P_routes_host
    P_app -- "1" --> P_routes_images
    P_app -- "1" --> P_routes_keys
    P_app -- "1" --> P_routes_services
    P_app -- "1" --> P_routes_tasks
    P_app -- "1" --> P_tasks
    P_audit -- "1" --> P_db
    P_auth -- "1" --> P_audit
    P_auth -- "1" --> P_client_keys
    P_auth -- "1" --> P_config
    P_auth -- "1" --> P_rate_limit
    P_client_keys -- "1" --> P_db
    P_collector -- "1" --> P_config
    P_collector -- "1" --> P_container_metrics
    P_collector -- "1" --> P_db
    P_collector -- "1" --> P_docker_client
    P_collector -- "1" --> P_host_metrics
    P_db -- "1" --> P_sql_hub_client
    P_deps -- "1" --> P_collector
    P_deps -- "1" --> P_db
    P_deps -- "1" --> P_docker_client
    P_dev_hub_stream -- "1" --> P_config
    P_dev_hub_stream -- "1" --> P_dev_hub_settings
    P_host_metrics -- "1" --> P_config
    P_probes -- "1" --> P_config
    P_recreate -- "1" --> P_docker_client
    P_recreate -- "1" --> P_tasks
    P_routes_containers_ctl -- "1" --> P_audit
    P_routes_containers_ctl -- "1" --> P_auth
    P_routes_containers_ctl -- "1" --> P_db
    P_routes_containers_ctl -- "1" --> P_deps
    P_routes_containers_ctl -- "1" --> P_docker_client
    P_routes_containers_ctl -- "1" --> P_recreate
    P_routes_containers_ctl -- "1" --> P_tasks
    P_routes_containers_ro -- "1" --> P_auth
    P_routes_containers_ro -- "1" --> P_container_metrics
    P_routes_containers_ro -- "1" --> P_db
    P_routes_containers_ro -- "1" --> P_deps
    P_routes_containers_ro -- "1" --> P_docker_client
    P_routes_dev_hub_stream -- "1" --> P_auth
    P_routes_dev_hub_stream -- "1" --> P_dev_hub_settings
    P_routes_dev_hub_stream -- "1" --> P_dev_hub_stream
    P_routes_exec -- "1" --> P_audit
    P_routes_exec -- "1" --> P_auth
    P_routes_exec -- "1" --> P_config
    P_routes_exec -- "1" --> P_deps
    P_routes_health -- "1" --> P_collector
    P_routes_health -- "1" --> P_db
    P_routes_health -- "1" --> P_deps
    P_routes_health -- "1" --> P_docker_client
    P_routes_host -- "1" --> P_auth
    P_routes_host -- "1" --> P_collector
    P_routes_host -- "1" --> P_db
    P_routes_host -- "1" --> P_deps
    P_routes_host -- "1" --> P_downsample
    P_routes_images -- "1" --> P_audit
    P_routes_images -- "1" --> P_auth
    P_routes_images -- "1" --> P_db
    P_routes_images -- "1" --> P_deps
    P_routes_images -- "1" --> P_docker_client
    P_routes_images -- "1" --> P_recreate
    P_routes_images -- "1" --> P_tasks
    P_routes_keys -- "1" --> P_audit
    P_routes_keys -- "1" --> P_auth
    P_routes_keys -- "1" --> P_client_keys
    P_routes_keys -- "1" --> P_config
    P_routes_services -- "1" --> P_auth
    P_routes_services -- "1" --> P_config
    P_routes_services -- "1" --> P_db
    P_routes_services -- "1" --> P_deps
    P_routes_services -- "1" --> P_probes
    P_routes_tasks -- "1" --> P_auth
    P_routes_tasks -- "1" --> P_deps
```

## 4. Packages and modules

| ID | Package | Layer | Files | Role | Tests | Verified in |
|---|---|---|---|---|---|---|
| P-app | app | Entry | 1 |  |  | agent import scan (ast) |
| P-audit | audit | Data | 1 |  |  | agent import scan (ast) |
| P-auth | auth | Security | 1 |  |  | agent import scan (ast) |
| P-client_keys | client_keys | Data | 1 |  |  | agent import scan (ast) |
| P-collector | collector | Services | 1 |  |  | agent import scan (ast) |
| P-config | config | Config | 1 |  |  | agent import scan (ast) |
| P-container_metrics | container_metrics | Platform | 1 |  |  | agent import scan (ast) |
| P-db | db | Data | 1 |  |  | agent import scan (ast) |
| P-deps | deps | Platform | 1 |  |  | agent import scan (ast) |
| P-dev_hub_settings | dev_hub_settings | Services | 1 |  |  | agent import scan (ast) |
| P-dev_hub_stream | dev_hub_stream | Services | 1 |  |  | agent import scan (ast) |
| P-docker_client | docker_client | Platform | 1 |  |  | agent import scan (ast) |
| P-downsample | downsample | Data | 1 |  |  | agent import scan (ast) |
| P-host_metrics | host_metrics | Platform | 1 |  |  | agent import scan (ast) |
| P-probes | probes | Services | 1 |  |  | agent import scan (ast) |
| P-rate_limit | rate_limit | Security | 1 |  |  | agent import scan (ast) |
| P-recreate | recreate | Services | 1 |  |  | agent import scan (ast) |
| P-routes_containers_ctl | routes_containers_ctl | Routes | 1 |  |  | agent import scan (ast) |
| P-routes_containers_ro | routes_containers_ro | Routes | 1 |  |  | agent import scan (ast) |
| P-routes_dev_hub_stream | routes_dev_hub_stream | Routes | 1 |  |  | agent import scan (ast) |
| P-routes_exec | routes_exec | Routes | 1 |  |  | agent import scan (ast) |
| P-routes_health | routes_health | Routes | 1 |  |  | agent import scan (ast) |
| P-routes_host | routes_host | Routes | 1 |  |  | agent import scan (ast) |
| P-routes_images | routes_images | Routes | 1 |  |  | agent import scan (ast) |
| P-routes_keys | routes_keys | Routes | 1 |  |  | agent import scan (ast) |
| P-routes_services | routes_services | Routes | 1 |  |  | agent import scan (ast) |
| P-routes_tasks | routes_tasks | Routes | 1 |  |  | agent import scan (ast) |
| P-sql_hub_client | sql_hub_client | Data | 1 |  |  | agent import scan (ast) |
| P-stubs | stubs | Services | 1 |  |  | agent import scan (ast) |
| P-tasks | tasks | Services | 1 |  |  | agent import scan (ast) |

## 5. Module-load dependencies

Every top-level import between two packages, with its count. These are the dependencies that run when the application starts.

| From | To | Imports | Note |
|---|---|---|---|
| P-app | P-collector | 1 |  |
| P-app | P-config | 1 |  |
| P-app | P-db | 1 |  |
| P-app | P-docker_client | 1 |  |
| P-app | P-routes_containers_ctl | 1 |  |
| P-app | P-routes_containers_ro | 1 |  |
| P-app | P-routes_dev_hub_stream | 1 |  |
| P-app | P-routes_exec | 1 |  |
| P-app | P-routes_health | 1 |  |
| P-app | P-routes_host | 1 |  |
| P-app | P-routes_images | 1 |  |
| P-app | P-routes_keys | 1 |  |
| P-app | P-routes_services | 1 |  |
| P-app | P-routes_tasks | 1 |  |
| P-app | P-tasks | 1 |  |
| P-audit | P-db | 1 |  |
| P-auth | P-audit | 1 |  |
| P-auth | P-client_keys | 1 |  |
| P-auth | P-config | 1 |  |
| P-auth | P-rate_limit | 1 |  |
| P-client_keys | P-db | 1 |  |
| P-collector | P-config | 1 |  |
| P-collector | P-container_metrics | 1 |  |
| P-collector | P-db | 1 |  |
| P-collector | P-docker_client | 1 |  |
| P-collector | P-host_metrics | 1 |  |
| P-db | P-sql_hub_client | 1 |  |
| P-deps | P-collector | 1 |  |
| P-deps | P-db | 1 |  |
| P-deps | P-docker_client | 1 |  |
| P-dev_hub_stream | P-config | 1 |  |
| P-dev_hub_stream | P-dev_hub_settings | 1 |  |
| P-host_metrics | P-config | 1 |  |
| P-probes | P-config | 1 |  |
| P-recreate | P-docker_client | 1 |  |
| P-recreate | P-tasks | 1 |  |
| P-routes_containers_ctl | P-audit | 1 |  |
| P-routes_containers_ctl | P-auth | 1 |  |
| P-routes_containers_ctl | P-db | 1 |  |
| P-routes_containers_ctl | P-deps | 1 |  |
| P-routes_containers_ctl | P-docker_client | 1 |  |
| P-routes_containers_ctl | P-recreate | 1 |  |
| P-routes_containers_ctl | P-tasks | 1 |  |
| P-routes_containers_ro | P-auth | 1 |  |
| P-routes_containers_ro | P-container_metrics | 1 |  |
| P-routes_containers_ro | P-db | 1 |  |
| P-routes_containers_ro | P-deps | 1 |  |
| P-routes_containers_ro | P-docker_client | 1 |  |
| P-routes_dev_hub_stream | P-auth | 1 |  |
| P-routes_dev_hub_stream | P-dev_hub_settings | 1 |  |
| P-routes_dev_hub_stream | P-dev_hub_stream | 1 |  |
| P-routes_exec | P-audit | 1 |  |
| P-routes_exec | P-auth | 1 |  |
| P-routes_exec | P-config | 1 |  |
| P-routes_exec | P-deps | 1 |  |
| P-routes_health | P-collector | 1 |  |
| P-routes_health | P-db | 1 |  |
| P-routes_health | P-deps | 1 |  |
| P-routes_health | P-docker_client | 1 |  |
| P-routes_host | P-auth | 1 |  |
| P-routes_host | P-collector | 1 |  |
| P-routes_host | P-db | 1 |  |
| P-routes_host | P-deps | 1 |  |
| P-routes_host | P-downsample | 1 |  |
| P-routes_images | P-audit | 1 |  |
| P-routes_images | P-auth | 1 |  |
| P-routes_images | P-db | 1 |  |
| P-routes_images | P-deps | 1 |  |
| P-routes_images | P-docker_client | 1 |  |
| P-routes_images | P-recreate | 1 |  |
| P-routes_images | P-tasks | 1 |  |
| P-routes_keys | P-audit | 1 |  |
| P-routes_keys | P-auth | 1 |  |
| P-routes_keys | P-client_keys | 1 |  |
| P-routes_keys | P-config | 1 |  |
| P-routes_services | P-auth | 1 |  |
| P-routes_services | P-config | 1 |  |
| P-routes_services | P-db | 1 |  |
| P-routes_services | P-deps | 1 |  |
| P-routes_services | P-probes | 1 |  |
| P-routes_tasks | P-auth | 1 |  |
| P-routes_tasks | P-deps | 1 |  |

## 6. Cycles

A cycle is two packages that import each other at module load. The application works today because the import order happens to resolve; a change to the order can break it.

None found.

## 7. Services and applets

Services are the running units. Each is built from the same repository.

| Service | Built from | Runs | Depends on |
|---|---|---|---|
| pi-hub-agent | agent/Dockerfile | FastAPI app (app.py) with the collector loop | SQL-Hub, Docker socket, host mount |

## 8. Development operations

The steps a change takes from source to a running service, and the checks at each step.

```mermaid
flowchart LR
    OP_1["Start"]
    OP_2["Collect"]
```

| ID | Operation | What it does | Check or gate | Verified in |
|---|---|---|---|---|
| OP-1 | Start | app.py builds the database, collector and routers | Health route | agent/app.py |
| OP-2 | Collect | Collector samples host and containers | Retention run | agent/collector.py |

## 9. Findings and decisions

Each finding was verified in code or the build files. Each names the decision needed. Nothing here changes the code.

| ID | Finding | Decision needed |
|---|---|---|
| F-SED-1 | No module-level import cycles were found. Lazy imports are listed separately. |  |

## 10. Change log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1 | 2026-12-15 | Generated from source. | ea-sed-create |

## Review and approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Author | ea-sed-create | Generated | 2026-12-15 |
| Reviewer | [pending] | [pending] | [pending] |
| Approver | Not verified | [pending] | [pending] |

---

_Based on: The Open Group, TOGAF Standard, Architecture Content (2022), section 3.6.5 Phase C, Software Engineering Diagram (PDF page 67, printed page 57)._
