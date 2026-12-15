---
artefact: scope
item: enhancement-239
ref: "[239] Pi-Hub is behind ISP CGNAT - public access now via Cloudflare Tunnel, not port-forward"
project: pi-hub
version: 1
status: draft             # draft | awaiting-approval | approved | superseded (state.json is authoritative)
supersedes: null
based_on: []
created: 2026-12-15T10:27:58Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [239] Pi-Hub is behind ISP CGNAT - public access now via Cloudflare Tunnel, not port-forward

## Problem or goal
The Pi sits behind the ISP's carrier-grade NAT (RFC 6598 addresses in hops 2 and 3), so no inbound port can be reached from the internet, and port-forwarding on the TP-Link cannot fix it. The item asks for public access through a Cloudflare Tunnel instead. The item's own description records that the tunnel is already in place for n8n.

## Current state (as-is)
- **Tunnel is live.** `https://n8n.sparbier.co.za/healthz` returned `200` from this session (2026-12-15), which is an outbound check from this machine, not from the LAN.
- **Where it lives.** The tunnel config, credentials and the `cloudflared-n8n` service are in `/opt/docker/n8n/` on the Pi (`docker-compose.yml`, `cloudflared/config.yml`, `cloudflared/cert.pem`, and the tunnel credentials file). That is the n8n deploy target, not this repository. Read over SSH: the compose file defines `cloudflared-n8n`, and the cloudflared directory holds the config.
- **pi-hub repository.** `src/config/services.js` (around line 204-211) lists n8n as `url: 'http://n8n.pi-hub.local'`, the LAN address. That entry is unaffected by the tunnel. No file in this repo mentions Cloudflare, the tunnel or CGNAT (grep of `docs/`, `README*`, `.claude/memory.md`, `docker-compose*.yml` and `nginx.conf`).
- **Docs and code.** No doc in this repo records the public-access path, so there is no doc to correct for the tunnel itself.

## In scope
- Nothing in this repository changes. The tunnel is built and running in another project's deploy target (the n8n deployment on the Pi). Per the cross-project rule, this session does not change files under `/opt/docker/n8n`.
- Decide how the item is closed (Q1), and record the follow-up decisions the item raises (Q2, Q3).

## Out of scope
- Any change to `/opt/docker/n8n` or to the Cloudflare account. Those belong to the n8n project or to the user.
- Publishing other pi-hub services through the tunnel. Each would be its own item (see Q3).
- Cloudflare Access policy for n8n (see Q2).

## Acceptance criteria
<!-- Written to DEV-Hub only if the user chooses to resolve the item (Q1, option a). -->
1. The n8n tunnel answers `https://n8n.sparbier.co.za/healthz` with HTTP 200 from outside the LAN (checked 2026-12-15).
2. The exposure decisions the item raised are recorded as questions, and each one is answered or filed as its own DEV-Hub item.

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| This repository | none | No change. |
| Pi deploy target (other project, n8n) | `/opt/docker/n8n/docker-compose.yml`, `/opt/docker/n8n/cloudflared/config.yml` | Already changed by the item's earlier work. Not touched here. |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| Cloudflare Tunnel `pi-hub-n8n` (id 8da60568-73c8-455a-a7e2-e3a8110bd05e) | Cloudflare account, run by `cloudflared-n8n` on the Pi (n8n project deploy target) | available | Outbound tunnel; ingress `n8n.sparbier.co.za -> http://n8n:5678` | Public n8n access | use |

## Constraints and fleet rules that apply
- Cross-project scope: this session may change only pi-hub files. The tunnel lives in the n8n deploy target and is not edited from here.
- Fleet networking: the tunnel reaches n8n container-to-container on `proxy-network`. Between containers the traffic is HTTP, which matches the HTTP-only rule.
- Secrets: the tunnel credentials file and `cert.pem` are not copied into this repo or into any artefact.

## Risks
- n8n is reachable from the internet with only its own login (Q2).
- Services that used nginx-proxy-manager for public access no longer receive public traffic (Q3).
- OAuth redirect URIs and webhook URLs registered elsewhere must use `https://n8n.sparbier.co.za/` without the `:5678` port (item's note 4). Not checked in this scope.

## Questions
- Q1: how to close the item (resolve as fixed, or keep open)
- Q2: whether n8n sits behind Cloudflare Access
- Q3: whether any other pi-hub service is published through the tunnel

## Fast path
Not eligible. No change is needed in this project, and three open questions are required, so the item is closed through the nothing-to-build route once Q1 is answered.
