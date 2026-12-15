// The sidebar "Jump to" group is shown on every view ([103] Side-bar menu not displaying new categories categories).
import { test } from 'node:test'
import assert from 'node:assert/strict'
import services, { FLEET_GROUPS } from '../src/config/fleet.js'
import { jumpGroups } from '../src/config/sidebarGroups.js'

test('jumpGroups returns one item per fleet category, in FLEET_GROUPS order', () => {
  const group = jumpGroups(FLEET_GROUPS)
  assert.equal(group.label, 'Jump to')
  assert.deepEqual(group.items.map(i => i.id),
    ['grp-backends', 'grp-frontends', 'grp-infrastructure', 'grp-tools'])
  assert.deepEqual(group.items.map(i => i.label),
    FLEET_GROUPS.map(g => g.label))
})

test('jumpGroups takes no view, so the list is the same on every view', () => {
  const first = jumpGroups(FLEET_GROUPS)
  const second = jumpGroups(FLEET_GROUPS)
  assert.deepEqual(first, second)
  assert.equal(jumpGroups.length, 1, 'the function takes the category list only')
})

test('jumpGroups with no usable input returns an empty item list and does not throw', () => {
  assert.deepEqual(jumpGroups(undefined).items, [])
  assert.deepEqual(jumpGroups(null).items, [])
  assert.deepEqual(jumpGroups([]).items, [])
})

test('every service group id is a FLEET_GROUPS id, so no service is left without a category', () => {
  const ids = new Set(FLEET_GROUPS.map(g => g.id))
  for (const s of services) {
    if (s.group !== undefined) assert.ok(ids.has(s.group), `${s.id} group "${s.group}"`)
  }
})
