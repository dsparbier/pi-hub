/* The Pi-Hub application fleet, as the console monitors it.
 *
 * No key is held here. The console's own nginx (nginx/templates/default.conf.template)
 * holds every key and adds it server-side (bug-928, FLEET-ACCESS-STANDARD 9.2, Mode A).
 * The browser calls same-origin paths only:
 *   migrated backends (`adminBase`): /svc/<id>/api/admin/health and /api/admin/config
 *   pi-hub-agent (`base`): /agent/…
 * everything else: `healthUrl` (JSON /health) or `pingUrl` (no-cors HEAD).
 */
const HOST = 'http://pi-hub.local'

/* pi-hub-agent — the FastAPI sidecar in this same compose project. It has no
 * published port; the browser reaches it through the console's own nginx at
 * `/agent/…` (single origin, no CORS). nginx picks the read or admin key by path. */
export const AGENT = {
  id: 'pi-hub-agent',
  base: '/agent',
  healthUrl: '/agent/health',
}

export const FLEET_GROUPS = [
  { id: 'backends',       label: 'Fleet backends' },
  { id: 'frontends',      label: 'Frontends' },
  { id: 'infrastructure', label: 'Infrastructure' },
  { id: 'tools',          label: 'Tools & automation' },
]

const services = [
  // ── migrated fleet backends ─────────────────────────────────────────
  {
    id: 'sql-hub', label: 'SQL-Hub', icon: 'database', group: 'backends',
    blurb: 'SQLite REST API — the fleet data layer', port: 1234,
    healthUrl: `${HOST}:1234/health`,
    adminBase: '/svc/sql-hub',
    open: `${HOST}:1234/admin`,
  },
  {
    id: 'dev-hub', label: 'DEV-Hub', icon: 'activity', group: 'backends',
    blurb: 'Bug / feature / enhancement tracker', port: 38103,
    healthUrl: `${HOST}:38103/health`,
    adminBase: '/svc/dev-hub',
    open: 'http://dev-hub.pi-hub.local',
  },
  {
    id: 'ai-hub', label: 'AI-Hub', icon: 'activity', group: 'backends',
    blurb: 'Agent / LLM orchestration', port: 8282,
    healthUrl: `${HOST}:8282/health`,
    adminBase: '/svc/ai-hub',
    open: `${HOST}:8282/docs`,
  },
  {
    id: 'fin-hub', label: 'Fin-Hub', icon: 'activity', group: 'backends',
    blurb: 'Personal finance', port: 38100,
    healthUrl: `${HOST}:38100/health`,
    adminBase: '/svc/fin-hub',
    open: 'http://fin-hub.pi-hub.local',
  },
  {
    id: 'invest-hub', label: 'Invest-Hub', icon: 'activity', group: 'backends',
    blurb: 'Portfolio & investments', port: 38101,
    healthUrl: `${HOST}:38101/health`,
    adminBase: '/svc/invest-hub',
    open: 'http://invest-hub.pi-hub.local',
  },
  {
    id: 'knowledge-hub', label: 'Knowledge-Hub', icon: 'search', group: 'backends',
    blurb: 'Document store (relational, on SQL-Hub)', port: 38105,
    healthUrl: `${HOST}:38105/health`,
    adminBase: '/svc/knowledge-hub',
    open: 'http://knowledge-hub.pi-hub.local',
  },
  {
    id: 'tool-hub', label: 'Tool-Hub', icon: 'settings', group: 'backends',
    blurb: 'Python function / applet gateway', port: 8002,
    healthUrl: `${HOST}:8002/health`,
    adminBase: '/svc/tool-hub',
    open: `${HOST}:8002/docs`,
  },

  // ── frontends ───────────────────────────────────────────────────────
  { id: 'fin-hub-web',       label: 'Fin-Hub UI',       icon: 'monitor', group: 'frontends', blurb: 'Vue SPA', pingUrl: 'http://fin-hub.pi-hub.local/',       open: 'http://fin-hub.pi-hub.local' },
  { id: 'invest-hub-web',    label: 'Invest-Hub UI',    icon: 'monitor', group: 'frontends', blurb: 'Vue SPA', pingUrl: 'http://invest-hub.pi-hub.local/',    open: 'http://invest-hub.pi-hub.local' },
  { id: 'knowledge-hub-web', label: 'Knowledge-Hub UI', icon: 'monitor', group: 'frontends', blurb: 'Vue SPA', pingUrl: 'http://knowledge-hub.pi-hub.local/', open: 'http://knowledge-hub.pi-hub.local' },
  { id: 'excalibur-web',     label: 'Excalibur',        icon: 'monitor', group: 'frontends', blurb: 'Pentest console', pingUrl: 'http://excalibur.pi-hub.local/', open: 'http://excalibur.pi-hub.local' },

  // ── infrastructure ──────────────────────────────────────────────────
  { id: 'adguard', label: 'AdGuard Home', icon: 'contrast', group: 'infrastructure', blurb: 'DNS ad/tracker blocking + LAN DNS', pingUrl: 'http://adguard.pi-hub.local/', open: 'http://adguard.pi-hub.local' },
  { id: 'npm',     label: 'NGINX Proxy Manager', icon: 'panel-left', group: 'infrastructure', blurb: 'Reverse proxy for *.pi-hub.local', pingUrl: 'http://npm.pi-hub.local/', open: 'http://npm.pi-hub.local' },
  { id: 'portainer', label: 'Portainer', icon: 'settings', group: 'infrastructure', blurb: 'Container management', pingUrl: 'http://portainer.pi-hub.local/', open: 'http://portainer.pi-hub.local' },
  // Beszel stays listed during the ~1–2 week parallel run. Drop this entry at
  // cutover once the parity checklist passes (docs/PLAN-monitoring-consolidation.md §8).
  { id: 'beszel',  label: 'Beszel', icon: 'activity', group: 'infrastructure', blurb: 'Host & container metrics (being retired → pi-hub-agent)', pingUrl: 'http://beszel.pi-hub.local/', open: 'http://beszel.pi-hub.local' },
  // Native metrics + read-only container sidecar in this compose project. Same-origin
  // JSON /health — useFleetHealth polls it unchanged.
  { id: 'pi-hub-agent', label: 'Pi-Hub Agent', icon: 'box', group: 'infrastructure', blurb: 'Native metrics + container mgmt sidecar', healthUrl: '/agent/health' },

  // ── tools & automation ──────────────────────────────────────────────
  { id: 'ollama',    label: 'Ollama', icon: 'activity', group: 'tools', blurb: 'Local LLM runtime', healthUrl: `${HOST}:11434/`, open: `${HOST}:11434` },
  { id: 'open-webui', label: 'Open WebUI', icon: 'monitor', group: 'tools', blurb: 'Chat UI for Ollama', pingUrl: 'http://ai.pi-hub.local/', open: 'http://ai.pi-hub.local' },
  { id: 'n8n',       label: 'n8n', icon: 'activity', group: 'tools', blurb: 'Workflow automation', pingUrl: 'http://n8n.pi-hub.local/', open: 'http://n8n.pi-hub.local' },
  { id: 'jarvis-ui', label: 'Jarvis UI', icon: 'monitor', group: 'tools', blurb: 'Voice assistant UI', pingUrl: 'http://jarvis.pi-hub.local/', open: 'http://jarvis.pi-hub.local' },
]

export default services
export const BACKENDS = services.filter(s => s.adminBase)
