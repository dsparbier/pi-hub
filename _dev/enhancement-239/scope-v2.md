---
artefact: scope
item: enhancement-239
ref: "[239] Pi-Hub is behind ISP CGNAT - public access now via Cloudflare Tunnel, not port-forward"
project: pi-hub
version: 2
status: final
supersedes: scope-v1.md
based_on: []
created: 2026-12-15T10:31:30Z
agent: claude-code
device: ubuntu-wsl
---

# Scope: [239] Pi-Hub is behind ISP CGNAT - public access now via Cloudflare Tunnel, not port-forward

Version 2 records the answers to Q1, Q2 and Q3 (scope v1). The as-is analysis is unchanged from v1.

## Problem or goal
The Pi sits behind the ISP's carrier-grade NAT, so no inbound port is reachable from the internet, and port-forwarding cannot fix it. The fix is an outbound Cloudflare Tunnel. The tunnel is live for n8n only, and the item's remaining work is the exposure decisions it raised.

## Current state (as-is)
- **Tunnel is live.** `https://n8n.sparbier.co.za/healthz` returned `200` from this session (2026-12-15), an outbound check from this machine.
- **Where it lives.** The tunnel config, credentials and the `cloudflared-n8n` service are in `/opt/docker/n8n/` on the Pi (`docker-compose.yml`, `cloudflared/config.yml`). That is the n8n deploy target, not this repository.
- **The tunnel serves n8n only.** Its ingress is `n8n.sparbier.co.za -> http://n8n:5678`. No other service is routed through it.
- **pi-hub repository.** `src/config/services.js` (around line 204-211) keeps n8n at `http://n8n.pi-hub.local`, the LAN address. No file in this repo needs to change for the tunnel.

## In scope
- Closing [239] as resolved (Q1, answer a).
- Recording the exposure decisions: n8n goes behind Cloudflare Access (Q2, answer a), filed as [743] Put Cloudflare Access in front of n8n (public via tunnel) in the n8n project; no other pi-hub service is published (Q3, answer a).

## Out of scope
- Any change to `/opt/docker/n8n` or to the Cloudflare account. Cloudflare Access is configured there, under the n8n project ([743]).
- Publishing any other pi-hub service through the tunnel. Q3 chose no.
- Any change to this repository's code.

## Acceptance criteria
1. The n8n tunnel answers `https://n8n.sparbier.co.za/healthz` with HTTP 200 from outside the LAN (checked 2026-12-15).
2. The exposure decisions are recorded: n8n behind Cloudflare Access is filed as [743] Put Cloudflare Access in front of n8n (public via tunnel), and no other pi-hub service is published through the tunnel (Q3 answer a).

## Affected areas
| Area | Files / modules | Change |
|---|---|---|
| This repository | none | No change. |
| n8n deploy target (other project) | `/opt/docker/n8n/docker-compose.yml`, `/opt/docker/n8n/cloudflared/config.yml` | Already changed by the item's earlier work. Access follow-up is [743], not done here. |

## Dependencies
| Dependency | Provider | Status | Contract | Needed for | Action |
|---|---|---|---|---|---|
| Cloudflare Tunnel `pi-hub-n8n` (id 8da60568-73c8-455a-a7e2-e3a8110bd05e) | Cloudflare account, run by `cloudflared-n8n` on the Pi (n8n project) | available | Outbound tunnel; ingress `n8n.sparbier.co.za -> http://n8n:5678` | Public n8n access | use |
| Cloudflare Access policy for n8n | Cloudflare account (n8n project) | pending | none yet | Identity gate in front of n8n | follow-up [743] |

## Constraints and fleet rules that apply
- Cross-project scope: this session changes only pi-hub files. The tunnel and the Access follow-up belong to the n8n deploy target and project.
- Fleet networking: the tunnel reaches n8n container-to-container on `proxy-network` (HTTP between containers).
- Secrets: the tunnel credentials and `cert.pem` are not copied into this repo or any artefact.

## Risks
- Until [743] is done, n8n is reachable from the internet with only its own login.
- Services that used nginx-proxy-manager for public access no longer receive public traffic. Q3 accepts this: they stay LAN-only.
- OAuth redirect URIs and webhook URLs registered elsewhere must use `https://n8n.sparbier.co.za/` without the `:5678` port. Not checked in this scope; the n8n project should confirm it.

## Questions
- Q1: resolve as fixed (answer a)
- Q2: Cloudflare Access in front of n8n (answer a, filed as [743])
- Q3: no other service published through the tunnel (answer a)

## Fast path
Not eligible for the fast path: the item needed three user decisions. No code change is needed in this project, so the item closes through the nothing-to-build route.
