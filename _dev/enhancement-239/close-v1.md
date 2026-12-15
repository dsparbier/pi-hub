---
artefact: close
item: enhancement-239
ref: "[239] Pi-Hub is behind ISP CGNAT - public access now via Cloudflare Tunnel, not port-forward"
project: pi-hub
status: final
created: 2026-12-15T10:32:00Z
agent: claude-code
device: ubuntu-wsl
---

# Close: [239] Pi-Hub is behind ISP CGNAT - public access now via Cloudflare Tunnel, not port-forward

**Outcome:** resolved as fixed in DEV-Hub (status `done`), on the user's answers to Q1, Q2 and Q3 (scope v2).

**Why Build to Document did not run:** the fix is already live in the n8n deploy target (`/opt/docker/n8n`, the `pi-hub-n8n` tunnel), not in this repository. No pi-hub code change was needed, so there was nothing to build, verify, package or document in this project.

**Evidence:** `https://n8n.sparbier.co.za/healthz` returned HTTP 200 from this session (2026-12-15).

**Follow-up:** [743] Put Cloudflare Access in front of n8n (public via tunnel), filed in the n8n project (DEV-Hub project 41).

**Not done here:** Cloudflare Access configuration (n8n project), and the OAuth/webhook URL check (scope v2 risks).
