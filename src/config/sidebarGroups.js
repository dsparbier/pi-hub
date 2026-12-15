// The sidebar's "Jump to" group, built from the fleet categories (FLEET_GROUPS).
// Shown on every view. Choosing an item on a view other than the console opens
// the console and scrolls to the group (see App.jsx). [103] Side-bar menu not displaying new categories categories.
export function jumpGroups(fleetGroups) {
  const list = Array.isArray(fleetGroups) ? fleetGroups : []
  return {
    label: 'Jump to',
    items: list.map(g => ({
      id: `grp-${g.id}`, label: g.label, icon: 'chevron-left',
    })),
  }
}
