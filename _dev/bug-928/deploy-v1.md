---
artefact: deploy
item: bug-928
ref: "[928] Pi-Hub console ships default agent keys in the browser bundle"
project: pi-hub
version: 1
status: final
based_on: [package-v1.md]
---

# Deploy: [928] Pi-Hub console ships default agent keys in the browser bundle

## Gates
- Local: clean, on `main`, pushed (`origin/main` = `87ffb94`), tags `ui-v1.8.3` and `api-v0.3.4` present.
- Pi: checkout `/opt/docker/pi-hub` clean on `main`, fast-forward from `decd6fb` to `87ffb94`. The Pi's `.env` had no `SVC_*` keys; five were added from the central secrets file, and `SVC_FIN_HUB_KEY` and `SVC_INVEST_HUB_KEY` kept the current `super-secret-key` (per the user's instruction). Names checked; no values printed.
- The `.env` backup went to the Pi user's home (`~/pi-hub-env-bak-bug928`), outside the checkout. Delete it once the deploy is confirmed.

## Result
- Containers: `pi-hub` and `pi-hub-agent` running, restarts 0. Agent `(healthy)`.
- Console `/`: 200. Seven `/svc/<id>/api/admin/health` routes: 200 each. Agent `/health`: 200, reports version 0.3.4. Agent `/api/containers` through the console: 200.
- Served bundle: no old literal keys (checked inside the container).
- Rollback point: `decd6fb` (Pi) and tags `ui-v1.8.2`, `api-v0.3.3`.

## DEV-Hub
Deployment recorded: production, UI 1.8.3, release 7, item [928] Pi-Hub console ships default agent keys in the browser bundle, status succeeded.
