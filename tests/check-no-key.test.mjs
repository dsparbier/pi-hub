// The bundle scanner (scripts/check-no-key.mjs) finds a literal key and reports no value.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { mkdtempSync, writeFileSync, mkdirSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { scan } from '../scripts/check-no-key.mjs'

// Built at run time so this file does not contain the key it checks for.
const LEAKED = ['super', 'secret', 'key'].join('-')

test('the source tree has no literal keys', () => {
  assert.deepEqual(scan(['src', 'index.html']), [])
})

test('a file that carries a literal key is reported by line, not by value', () => {
  const dir = mkdtempSync(join(tmpdir(), 'keyscan-'))
  mkdirSync(join(dir, 'assets'))
  writeFileSync(join(dir, 'assets', 'app.js'), `const a = 1\nconst k = "${LEAKED}"\n`)
  const hits = scan([dir])
  assert.equal(hits.length, 1)
  assert.equal(hits[0].line, 2)
  assert.equal(JSON.stringify(hits).includes(LEAKED), false)
})

test('node_modules is not scanned', () => {
  const dir = mkdtempSync(join(tmpdir(), 'keyscan-nm-'))
  mkdirSync(join(dir, 'node_modules'))
  writeFileSync(join(dir, 'node_modules', 'x.js'), LEAKED)
  assert.deepEqual(scan([dir]), [])
})
