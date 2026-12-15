// The console applies the saved health refresh and timeout; Local Domain is gone (bug-159).
// [159] Health refresh interval/timeout/local-domain settings are stored but never applied
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { healthPollSettings, DEFAULT_REFRESH_MS, DEFAULT_TIMEOUT_MS } from '../src/config/healthSettings.js'

test('defaults: an empty config gives a 30000 ms refresh and a 5000 ms timeout', () => {
  assert.deepEqual(healthPollSettings({}), { intervalMs: 30000, timeoutMs: 5000 })
  assert.equal(DEFAULT_REFRESH_MS, 30000)
  assert.equal(DEFAULT_TIMEOUT_MS, 5000)
})

test('saved values are used', () => {
  assert.deepEqual(
    healthPollSettings({ healthRefreshMs: 15000, healthTimeoutMs: 10000 }),
    { intervalMs: 15000, timeoutMs: 10000 },
  )
})

test('a refresh of 0 means Off: it stays 0 and is not replaced by the default', () => {
  assert.equal(healthPollSettings({ healthRefreshMs: 0 }).intervalMs, 0)
})

test('invalid saved values fall back to the defaults (failure path)', () => {
  const bad = [
    { healthRefreshMs: '15000', healthTimeoutMs: '10000' },
    { healthRefreshMs: NaN, healthTimeoutMs: NaN },
    { healthRefreshMs: -1, healthTimeoutMs: 0 },
    { healthRefreshMs: null, healthTimeoutMs: undefined },
  ]
  for (const c of bad) {
    assert.deepEqual(healthPollSettings(c), { intervalMs: 30000, timeoutMs: 5000 }, JSON.stringify(c))
  }
})

test('a zero or negative timeout is not usable and falls back to the default', () => {
  assert.equal(healthPollSettings({ healthTimeoutMs: 0 }).timeoutMs, 5000)
  assert.equal(healthPollSettings({ healthTimeoutMs: -5 }).timeoutMs, 5000)
})

test('localDomain is gone from Settings and the stored defaults', () => {
  const settings = readFileSync(new URL('../src/components/Settings.jsx', import.meta.url), 'utf8')
  const config = readFileSync(new URL('../src/hooks/useConfig.js', import.meta.url), 'utf8')
  for (const src of [settings, config]) {
    assert.equal(/localDomain|Local Domain/.test(src), false)
  }
})
