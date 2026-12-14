#!/usr/bin/env node
// Fails if any literal key from the old console bundle appears in the given paths
// (bug-928, FLEET-ACCESS-STANDARD section 9.7). Keys are compared by SHA-256 digest of
// each word-like token, so this file never contains the keys it looks for.
// Usage: node scripts/check-no-key.mjs <dir-or-file> [...]     (exit 1 on any hit)

import { createHash } from 'node:crypto'
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

// SHA-256 digests of the literal keys removed from src/config/fleet.js.
export const FORBIDDEN_DIGESTS = new Set([
  '4fdef0c7b316f682947d0aa1b7a74ae055d4116294f88795714abae9bdb4101b',
  '91bf91c41ce35d99794bf4e7ab19023b063ec3a743fba111b425a48a81e3ded4',
  'baf698c16450117dbe6aee29419e1553d1c39cce63a080adfedd229a1d9c9391',
  '0b2deffa19bdec2a9c7bb35d85b19374179838738c8869080557a28545919732',
  'fdefc1502211498c6fe39fa38005431152f99d12933232e85866cb4d5b723727',
])

const SKIP_DIRS = new Set(['node_modules', '.git', '_dev'])
const TOKEN = /[A-Za-z0-9_-]{8,}/g

const digest = (s) => createHash('sha256').update(s).digest('hex')

function* files(path) {
  const st = statSync(path)
  if (st.isFile()) { yield path; return }
  for (const name of readdirSync(path)) {
    if (SKIP_DIRS.has(name)) continue
    yield* files(join(path, name))
  }
}

// Returns [{ file, line }] for every token whose digest is a forbidden key. The value is
// never returned, so the report cannot leak it.
export function scan(paths) {
  const hits = []
  for (const root of paths) {
    for (const file of files(root)) {
      let text
      try { text = readFileSync(file, 'utf8') } catch { continue }
      text.split('\n').forEach((line, i) => {
        for (const token of line.match(TOKEN) ?? []) {
          if (FORBIDDEN_DIGESTS.has(digest(token))) hits.push({ file, line: i + 1 })
        }
      })
    }
  }
  return hits
}

const isMain = process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]
if (isMain) {
  const paths = process.argv.slice(2)
  if (paths.length === 0) {
    console.error('usage: check-no-key.mjs <dir-or-file> [...]')
    process.exit(2)
  }
  const hits = scan(paths)
  for (const h of hits) console.error(`literal key found: ${h.file}:${h.line}`)
  if (hits.length) process.exit(1)
  console.log(`check-no-key: no literal keys in ${paths.join(', ')}`)
}
