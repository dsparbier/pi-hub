// Health-poll settings the console applies, read from the saved config (ph-config).
// [159] Health refresh interval/timeout/local-domain settings are stored but never applied.
export const DEFAULT_REFRESH_MS = 30000
export const DEFAULT_TIMEOUT_MS = 5000

// Returns the console's poll interval (0 = off, poll once on load only) and request timeout.
// A value that is missing or not usable falls back to the default. 0 is a real choice for the
// refresh (Off), but not for the timeout, which must be positive.
export function healthPollSettings(config = {}) {
  const r = config?.healthRefreshMs
  const t = config?.healthTimeoutMs
  const intervalMs = Number.isFinite(r) && r >= 0 ? r : DEFAULT_REFRESH_MS
  const timeoutMs = Number.isFinite(t) && t > 0 ? t : DEFAULT_TIMEOUT_MS
  return { intervalMs, timeoutMs }
}
