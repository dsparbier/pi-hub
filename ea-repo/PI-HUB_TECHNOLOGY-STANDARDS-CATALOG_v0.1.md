# Technology Standards Catalog v0.1

| Item | Value |
|---|---|
| Document | PI-HUB_TECHNOLOGY-STANDARDS-CATALOG_v0.1 |
| Deliverable | Technology Standards Catalog (TOGAF content framework) |
| Domain / kind | Technology / catalog |
| Project | Pi-Hub |
| Version | 0.1 |
| Status | Draft for review |
| Date | 2026-12-15 |
| Source commit | 2b6e781 |
| Owner | Not verified |
| Classification | Internal |

## 1. Purpose and scope

Lists the technology standards the Pi-Hub follows.

Not covered: anything listed under section 5.

## 2. Method and sources

| Reference | What it supports |
|---|---|
| ~/projects/CLAUDE.md | Fleet rules |
| ~/projects/_fleet/FLEET-STANDARD.md | Networking and config standard (referenced) |

## 3. Content

| ID | Standard | Source | Applies to |
|---|---|---|---|
| S-01 | Each hub is self-contained and HTTP-only; no shared Docker network between projects | ~/projects/CLAUDE.md | Compose files |
| S-02 | SQL data defaults to SQL-Hub, not a local database | ~/projects/CLAUDE.md | pi-hub-agent |
| S-03 | Secrets come from the central file only | ~/.claude/CLAUDE.md | .env on the Pi |
| S-04 | Tests required before a release (pytest) | ~/projects/CLAUDE.md | Agent and console |
| S-05 | Version strings in package.json and src/version.js are kept in step | .claude/CLAUDE.md | Console |

## 4. Findings and decisions

| ID | Finding | Why it matters | Decision needed / dashboard ref |
|---|---|---|---|
| F-TSC-1 | The fleet networking standard file is referenced but not read in this document. | Its content is not verified here. | Owner: read it at the next review. |

## 5. Not verified

Standards from other fleet documents not read here.

## 6. Change log and review

| Version | Date | Change | Reviewed by |
|---|---|---|---|
| 0.1 | 2026-12-15 | First version, from the repository and the live check. | pending |
