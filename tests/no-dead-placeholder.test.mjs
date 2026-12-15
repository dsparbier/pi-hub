// Guard against the dead Phase 2 placeholder widgets (DEV-Hub feature-155).
// WidgetPlaceholder.jsx had no importer and was removed. This test fails if its
// names or its deleted files come back under src/.
import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const DEAD_NAMES = ['WidgetPlaceholder', 'PhaseBadge']
const DEAD_FILES = [
  'src/components/WidgetPlaceholder.jsx',
  'src/components/WidgetPlaceholder.module.css',
]
const SCANNED_EXT = new Set(['.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx', '.css', '.html'])

// Returns a list of violations under <rootDir>/src. Empty when clean.
export function findDeadPlaceholderRefs(rootDir) {
  const violations = []
  const srcDir = path.join(rootDir, 'src')

  function walk(dir) {
    if (!fs.existsSync(dir)) return
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, entry.name)
      if (entry.isDirectory()) {
        walk(full)
      } else if (SCANNED_EXT.has(path.extname(entry.name))) {
        const text = fs.readFileSync(full, 'utf8')
        for (const name of DEAD_NAMES) {
          if (text.includes(name)) {
            violations.push(`${path.relative(rootDir, full)} mentions ${name}`)
          }
        }
      }
    }
  }
  walk(srcDir)

  for (const rel of DEAD_FILES) {
    if (fs.existsSync(path.join(rootDir, rel))) {
      violations.push(`${rel} exists again`)
    }
  }
  return violations
}

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const tmpRoots = []
after(() => {
  for (const d of tmpRoots) fs.rmSync(d, { recursive: true, force: true })
})

function fixture(files) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'no-dead-placeholder-'))
  tmpRoots.push(root)
  for (const [rel, text] of Object.entries(files)) {
    const full = path.join(root, rel)
    fs.mkdirSync(path.dirname(full), { recursive: true })
    fs.writeFileSync(full, text)
  }
  return root
}

test('real src tree has no placeholder references', () => {
  assert.deepEqual(findDeadPlaceholderRefs(repoRoot), [])
})

test('flags a source file that imports WidgetPlaceholder', () => {
  const root = fixture({
    'src/App.jsx': "import WidgetPlaceholder from './components/WidgetPlaceholder'\n",
  })
  const v = findDeadPlaceholderRefs(root)
  assert.equal(v.length, 1)
  assert.match(v[0], /src[\\/]App\.jsx mentions WidgetPlaceholder/)
})

test('flags PhaseBadge in a stylesheet', () => {
  const root = fixture({ 'src/x.css': '.PhaseBadge { color: red; }\n' })
  const v = findDeadPlaceholderRefs(root)
  assert.equal(v.length, 1)
  assert.match(v[0], /mentions PhaseBadge/)
})

test('flags a deleted file when it is restored', () => {
  const root = fixture({ 'src/components/WidgetPlaceholder.jsx': 'export default 1\n' })
  const v = findDeadPlaceholderRefs(root)
  assert.ok(v.some(x => x.includes('WidgetPlaceholder.jsx exists again')))
})

test('passes a clean fixture', () => {
  const root = fixture({ 'src/App.jsx': 'export default function App() { return null }\n' })
  assert.deepEqual(findDeadPlaceholderRefs(root), [])
})
