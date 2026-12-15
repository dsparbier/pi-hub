// Gate tests for [154] No automated tests, lint config, or CI (plan steps 2, 3, 5, 6).
// They read files only. No live service is needed.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync, existsSync } from 'node:fs'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { dirname, join } from 'node:path'

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..')
const read = (rel) => readFileSync(join(ROOT, rel), 'utf8')

test('eslint.config.js exists and exports a flat config array', async () => {
  const file = join(ROOT, 'eslint.config.js')
  assert.ok(existsSync(file), 'eslint.config.js is missing')
  const mod = await import(pathToFileURL(file).href)
  assert.ok(Array.isArray(mod.default), 'the default export must be a config array')
  assert.ok(mod.default.length > 0, 'the config array must not be empty')
})

test('package.json defines a lint script that runs eslint', () => {
  const pkg = JSON.parse(read('package.json'))
  assert.ok(pkg.scripts && typeof pkg.scripts.lint === 'string', 'scripts.lint is missing')
  assert.match(pkg.scripts.lint, /\beslint\b/, 'scripts.lint must run eslint')
})

test('ci.yml runs npm ci, lint, test and build on push to main', () => {
  assert.ok(existsSync(join(ROOT, '.github/workflows/ci.yml')), 'ci.yml is missing')
  const yml = read('.github/workflows/ci.yml')
  assert.match(yml, /^on:\s*\n\s+push:\s*\n\s+branches:\s*\[main\]/m, 'push trigger on main is missing')
  assert.match(yml, /^permissions:\s*\n\s+contents:\s*read/m, 'workflow must declare read-only permissions')
  // Each command must be an active step (a line starting with run:), not a comment or a substring.
  for (const cmd of ['npm ci', 'npm run lint', 'npm test', 'npm run build']) {
    const active = new RegExp(`^\\s*-?\\s*run:\\s*${cmd.replace(/ /g, '\\s+')}\\s*$`, 'm')
    assert.match(yml, active, `workflow does not run "${cmd}" as an active step`)
  }
})

test('ci.yml references no secrets', () => {
  const yml = read('.github/workflows/ci.yml')
  assert.ok(!/secrets\./.test(yml), 'the workflow must not reference secrets')
})
