# Pi-Hub — User Guide

Pi-Hub is the console for the fleet of self-hosted services. It lists each service, shows whether it is up, opens each one in a tabbed console, and shows the host's own status through the `pi-hub-agent` backend.

Sources: `src/config/groups.js` (sidebar groups), `src/config/services.js` (the service list), `src/components/Settings.jsx`, `src/components/ServiceConsole.jsx`, `src/components/LogViewer.jsx`.

## Layout

- **Sidebar**: four groups, collapsible. Each group lists its services. The groups are **Infrastructure**, **Monitoring**, **AI & Agents** and **Data & Tools**. The collapsed state is kept in your browser.
- **Dashboard**: one card per service, with its status, its description, and its links.
- **Navbar**: the hub name, the theme switch, and the buttons for Settings and the log viewer.

## Service health

Each service has a status that is one of **online**, **offline**, **warning** or **loading**.

- When the agent is running, its server-side probes decide the status. The console reads these results first (the IP Ping card and the status on each service). This works even when no browser is open.
- A service that has no agent probe falls back to a check from your browser. A service with a `healthUrl` is checked by a request to that URL. A service with only a ping URL is checked with a no-cors request, so a result of "online" there means the host answered, not that the app is healthy.
- A service that answers with an error status of 500 or more is offline. Any answer below 500, including 404, counts as online.

The **Auto-refresh interval** in Settings sets how often the console polls. The **Request timeout** sets how long a check waits before it reports a timeout.

## Service console

Selecting a service opens its console with one tab per view. Service-specific links appear as tabs as well. A service that cannot be reached shows its offline state in the console rather than an empty page.

## Settings

Open **Settings** from the navbar.

- **Hub Name**: shown in the sidebar and the browser title.
- **Hostname / IP**: used in the status bar and as the base for the browser health checks.
- **Auto-refresh interval** and **Request timeout**: as described above.
- **Theme**: Dark, Light or System.
- **Accent Color**: one of the presets.

Settings are saved in your browser (`localStorage`, keys starting `ph-`). Clearing the browser's site data resets them.

## Logs

The **Log Viewer** shows the console's own log buffer at DEBUG, INFO, WARN and ERROR. It is kept in the browser, so it clears on reload. Server-side logs are not shown here; they go to the agent's own log.

## Host and container views (agent)

The agent answers these views through the console's `/agent/` path:

- **Host**: CPU, memory, disk and network for the Pi, with a recent range.
- **Containers**: the containers on the host, with their state, restart count, and recent logs. Container actions (start, stop, restart, and others) need the admin key, which the console adds on the server. A stop or restart that you did not ask for is a sign to check the audit log.
- **Probe history**: for each service, its recent probes, newest first when the list is capped. The history keeps at most the newest 1000 rows for a range.

## When something looks wrong

- **Every service shows offline:** check the console's own network. If the agent view also fails, the host is unreachable from your browser.
- **One service shows offline:** open its console, then check the service itself. The probe times out after `PROBE_TIMEOUT_S`.
- **The page does not load after an update:** reload with the cache cleared. The version shown in the sidebar and the start-up block tells you which build is running.
