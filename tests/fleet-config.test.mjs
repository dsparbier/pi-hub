// The console bundle holds no key and proxies backends same-origin (bug-928).
import { test } from 'node:test'
import assert from 'node:assert/strict'
import services, { AGENT, BACKENDS } from '../src/config/fleet.js'

test('migrated backends use same-origin /svc paths and carry no apiKey', () => {
  assert.equal(BACKENDS.length, 7)
  for (const s of BACKENDS) {
    assert.match(s.adminBase, /^\/svc\/[a-z-]+$/, `${s.id} adminBase`)
    assert.equal('apiKey' in s, false, `${s.id} must not carry apiKey`)
  }
})

test('pi-hub-agent entry has no key fields and a same-origin base', () => {
  assert.equal(AGENT.base, '/agent')
  assert.equal('readKey' in AGENT, false)
  assert.equal('adminKey' in AGENT, false)
  assert.ok(services.length > 0)
})
