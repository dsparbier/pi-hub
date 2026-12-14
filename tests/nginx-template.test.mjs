// The console's nginx template and start-up key check (bug-928). Rendering mirrors the
// image's envsubst step for the names the template uses. No Docker needed.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const template = readFileSync(join(root, 'nginx/templates/default.conf.template'), 'utf8')
const script = join(root, 'nginx/10-require-keys.sh')

// Values are test fixtures, never real keys.
const env = {
  AGENT_READ_KEY: 'fixture-read', AGENT_ADMIN_KEY: 'fixture-admin',
  SVC_SQL_HUB_KEY: 'fx-sql', SVC_DEV_HUB_KEY: 'fx-dev', SVC_AI_HUB_KEY: '',
  SVC_FIN_HUB_KEY: 'fx-fin', SVC_INVEST_HUB_KEY: 'fx-inv', SVC_KNOWLEDGE_HUB_KEY: 'fx-kh',
  SVC_TOOL_HUB_KEY: 'fx-tool',
  SVC_SQL_HUB_UPSTREAM: 'h:1', SVC_DEV_HUB_UPSTREAM: 'h:2', SVC_AI_HUB_UPSTREAM: 'h:3',
  SVC_FIN_HUB_UPSTREAM: 'h:4', SVC_INVEST_HUB_UPSTREAM: 'h:5',
  SVC_KNOWLEDGE_HUB_UPSTREAM: 'h:6', SVC_TOOL_HUB_UPSTREAM: 'h:7',
}

// Mirror envsubst: replace ${NAME} with its value, leave $var (nginx) untouched.
function render(tpl, vars) {
  return tpl.replace(/\$\{([A-Z_]+)\}/g, (m, name) => {
    if (!(name in vars)) throw new Error(`template uses unset ${name}`)
    return vars[name]
  })
}

test('rendered config has no unrendered variables', () => {
  const out = render(template, env)
  assert.equal(/\$\{[A-Z_]+\}/.test(out), false)
})

test('every migrated backend gets its health and config locations', () => {
  const out = render(template, env)
  const locs = out.match(/location = \/svc\/[a-z-]+\/api\/admin\/(health|config)/g) ?? []
  assert.equal(locs.length, 14)
})

test('agent reads use the read key; admin paths use the admin key', () => {
  const out = render(template, env)
  assert.match(out, /location ~ \^\/agent\/\(api\/containers/)
  assert.match(out, /X-API-Key "fixture-admin"/)
  assert.match(out, /X-API-Key "fixture-read"/)
})

test('no raw literal from the old bundle is rendered into the config', () => {
  const out = render(template, env)
  assert.equal(out.includes('super-secret-key'), false)
})

function runScript(vars) {
  return spawnSync('sh', [script], { env: { PATH: process.env.PATH, ...vars }, encoding: 'utf8' })
}

test('start-up check passes with every required name set (ai-hub key may be empty)', () => {
  const r = runScript(env)
  assert.equal(r.status, 0, r.stderr)
})

test('start-up check refuses to start and names the missing variable, not its value', () => {
  const vars = { ...env }
  delete vars.SVC_TOOL_HUB_KEY
  const r = runScript(vars)
  assert.equal(r.status, 1)
  assert.match(r.stderr, /SVC_TOOL_HUB_KEY/)
  assert.equal(r.stderr.includes('fixture'), false)
})

test('start-up check requires the optional ai-hub key to be defined, even when empty', () => {
  const vars = { ...env }
  delete vars.SVC_AI_HUB_KEY
  const r = runScript(vars)
  assert.equal(r.status, 1)
  assert.match(r.stderr, /SVC_AI_HUB_KEY/)
})
