// Choosing between the server-side probe (pi-hub-agent, feature-145) and the browser probe.
// Pure helpers, so the selection can be tested without a browser or a live agent.

export const AGENT_STATUS_URL = '/agent/api/services/status'
export const STATUS_FETCH_TIMEOUT_MS = 3000

// Find this service's row in the /api/services/status payload, or null.
export function findServiceRow(payload, serviceId) {
  if (!payload || payload.enabled !== true || !Array.isArray(payload.services)) return null
  return payload.services.find(r => r && r.service_id === serviceId) ?? null
}

// The IP Ping result from a server row, or null when the browser probe must run.
// `agentReachable` is false when the status request failed or probing is switched off.
export function pickPingSource(serverRow, agentReachable) {
  if (!agentReachable || !serverRow) return null
  return {
    status: serverRow.status,
    latency: serverRow.latency_ms ?? null,
    httpStatus: serverRow.http_status ?? null,
    checkedAt: typeof serverRow.ts === 'number' ? new Date(serverRow.ts * 1000).toISOString() : null,
    source: 'server',
  }
}

// Fetch the status payload from the agent through the console proxy. Resolves to the parsed
// payload, or null when the agent is unreachable, slow, or answers with an error.
export async function fetchServerStatus(fetchFn = fetch, timeoutMs = STATUS_FETCH_TIMEOUT_MS) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)
  try {
    const res = await fetchFn(AGENT_STATUS_URL, { signal: controller.signal })
    if (!res.ok) return null
    return await res.json()
  } catch {
    return null
  } finally {
    clearTimeout(timer)
  }
}

// Fleet health (feature-153): the result for a service that has only a ping URL, taken from the
// server probe row. Returns null when the browser no-cors ping must run instead.
// A 5xx or any non-online server status is down; only 'online' counts as up.
export function fleetPingFromServer(payload, serviceId) {
  const row = findServiceRow(payload, serviceId)
  const pick = pickPingSource(row, payload?.enabled === true)
  if (!pick) return null
  const up = pick.status === 'online'
  return {
    up,
    latency: up ? pick.latency : null,
    reason: up ? undefined : pick.status,
    httpStatus: pick.httpStatus,
    source: 'server',
  }
}
