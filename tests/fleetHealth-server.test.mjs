// feature-153: a ping-only service takes its status from the agent's server probe.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { fleetPingFromServer } from '../src/hooks/pingSource.js'

const payload = (rows, enabled = true) => ({ enabled, services: rows })
const row = (service_id, status, extra = {}) => ({ service_id, status, latency_ms: 12, http_status: 200, ts: 1, ...extra })

test('an online server row gives up with its latency, from the server', () => {
  const r = fleetPingFromServer(payload([row('n8n', 'online')]), 'n8n')
  assert.equal(r.up, true)
  assert.equal(r.latency, 12)
  assert.equal(r.source, 'server')
})

test('a 5xx server row is down, with its code kept (AC 2)', () => {
  const r = fleetPingFromServer(payload([row('n8n', 'offline', { latency_ms: null, http_status: 500 })]), 'n8n')
  assert.equal(r.up, false)
  assert.equal(r.reason, 'offline')
  assert.equal(r.httpStatus, 500)
})

test('a timeout row is down with reason timeout', () => {
  const r = fleetPingFromServer(payload([row('n8n', 'timeout', { latency_ms: null, http_status: null })]), 'n8n')
  assert.equal(r.up, false)
  assert.equal(r.reason, 'timeout')
})

test('no row for the service: null, so the no-cors ping runs (fallback)', () => {
  assert.equal(fleetPingFromServer(payload([row('other', 'online')]), 'n8n'), null)
})

test('probing switched off on the agent: null, so the fallback runs', () => {
  assert.equal(fleetPingFromServer(payload([row('n8n', 'online')], false), 'n8n'), null)
})

test('agent unreachable (no payload): null, so the fallback runs (failure path)', () => {
  assert.equal(fleetPingFromServer(null, 'n8n'), null)
})
