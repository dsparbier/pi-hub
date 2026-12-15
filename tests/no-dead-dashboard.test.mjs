// Guard against the dead legacy dashboard (DEV-Hub bug-992).
// Dashboard.jsx and HealthPanel.jsx were not rendered by the app, and useHealthCheck.js was only
// used by them. Their hard-coded 6 s timeout went with them. This test fails if the files come back
// or if a source file imports them again.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const DEAD_FILES = [
  'src/components/Dashboard.jsx',
  'src/components/Dashboard.module.css',
  'src/components/HealthPanel.jsx',
  'src/components/HealthPanel.module.css',
  'src/hooks/useHealthCheck.js',
]
const IMPORT_PATTERN = /(Dashboard|HealthPanel|useHealthCheck)(\.jsx|\.js)?['"]/

function sourceFiles(dir, out = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) sourceFiles(full, out)
    else if (/\.(jsx?|mjs|ts|tsx)$/.test(entry.name)) out.push(full)
  }
  return out
}

test('the dead files are gone', () => {
  for (const f of DEAD_FILES) {
    assert.equal(fs.existsSync(path.join(root, f)), false, `${f} should not exist`)
  }
})

test('no source file imports the removed modules (failure path: a re-added import is caught)', () => {
  const offenders = []
  for (const file of sourceFiles(path.join(root, 'src'))) {
    for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
      if (/^\s*import\b/.test(line) && IMPORT_PATTERN.test(line)) offenders.push(`${path.relative(root, file)}: ${line.trim()}`)
    }
  }
  assert.deepEqual(offenders, [])
})
