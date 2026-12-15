// Server-side probe selection for the IP Ping card (feature-145, plan T15).
// No live agent: fetch is faked, so these run offline.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import {
  findServiceRow, pickPingSource, fetchServerStatus, AGENT_STATUS_URL,
} from '../src/hooks/pingSource.js'

const payload = {
  enabled: true,
  services: [
    { service_id: 'nginx', ts: 1765771200, status: 'online', latency_ms: 4, http_status: 200 },
    { service_id: 'adguard', ts: 1765771200, status: 'offline', latency_ms: null, http_status: 503 },
  ],
}

test('a service with a server row gets the server result, labelled server', () => {
  const row = findServiceRow(payload, 'nginx')
  const ping = pickPingSource(row, true)
  assert.equal(ping.source, 'server')
  assert.equal(ping.status, 'online')
  assert.equal(ping.latency, 4)
  assert.equal(ping.httpStatus, 200)
  assert.equal(ping.checkedAt, new Date(1765771200 * 1000).toISOString())
})

test('a 5xx server row is shown as offline with its code', () => {
  const ping = pickPingSource(findServiceRow(payload, 'adguard'), true)
  assert.equal(ping.status, 'offline')
  assert.equal(ping.httpStatus, 503)
})

test('agent unreachable: no server result, so the browser probe runs', () => {
  assert.equal(pickPingSource(findServiceRow(payload, 'nginx'), false), null)
})

test('agent reachable but no row for the service: browser fallback', () => {
  assert.equal(findServiceRow(payload, 'pocketbase'), null)
  assert.equal(pickPingSource(null, true), null)
})

test('probing switched off on the agent: no rows are used', () => {
  const off = { enabled: false, services: [] }
  assert.equal(findServiceRow(off, 'nginx'), null)
})

test('malformed payloads are ignored, not thrown', () => {
  assert.equal(findServiceRow(null, 'nginx'), null)
  assert.equal(findServiceRow({ enabled: true, services: 'nope' }, 'nginx'), null)
  assert.equal(findServiceRow({ enabled: true, services: [null] }, 'nginx'), null)
})

test('fetchServerStatus returns the parsed payload from the console proxy path', async () => {
  let seen = null
  const fake = async (url) => { seen = url; return { ok: true, json: async () => payload } }
  const got = await fetchServerStatus(fake, 1000)
  assert.equal(seen, AGENT_STATUS_URL)
  assert.deepEqual(got, payload)
})

test('fetchServerStatus: a network error resolves to null (failure path)', async () => {
  const fake = async () => { throw new TypeError('Failed to fetch') }
  assert.equal(await fetchServerStatus(fake, 1000), null)
})

test('fetchServerStatus: an HTTP error resolves to null', async () => {
  const fake = async () => ({ ok: false, status: 502, json: async () => ({}) })
  assert.equal(await fetchServerStatus(fake, 1000), null)
})

test('fetchServerStatus: a request that never answers is aborted and resolves to null', async () => {
  const fake = (_url, { signal }) => new Promise((_res, rej) => {
    signal.addEventListener('abort', () => rej(new Error('aborted')))
  })
  assert.equal(await fetchServerStatus(fake, 20), null)
})
