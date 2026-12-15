// [991] No error boundary: any render error blanks the whole app
// The active view is wrapped in ErrorBoundary, so a render error shows a message and keeps the shell.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import ErrorBoundary from '../src/fleet/ErrorBoundary.js'

test('an error sets the error state with its message', () => {
  const state = ErrorBoundary.getDerivedStateFromError(new Error('bad value'))
  assert.deepEqual(state, { hasError: true, message: 'bad value' })
})

test('failure path: an error without a message still gives a readable state', () => {
  const state = ErrorBoundary.getDerivedStateFromError({})
  assert.equal(state.hasError, true)
  assert.equal(state.message, 'Unknown error')
})

test('no error: the children render unchanged', () => {
  const child = createElement('p', null, 'still here')
  const boundary = new ErrorBoundary({ children: child })
  assert.equal(boundary.render(), child)
})

test('an error shows the alert with a retry button and keeps the message', () => {
  const boundary = new ErrorBoundary({ children: createElement('p', null, 'x') })
  boundary.state = ErrorBoundary.getDerivedStateFromError(new Error('boom'))
  const html = renderToStaticMarkup(boundary.render())
  assert.match(html, /role="alert"/)
  assert.match(html, /boom/)
  assert.match(html, /Try again/)
})

test('retry clears the error state', () => {
  const boundary = new ErrorBoundary({ children: createElement('p', null, 'x') })
  boundary.state = { hasError: true, message: 'boom' }
  // Stand-in for React's updater: an unmounted instance cannot update its state.
  boundary.setState = (next) => { Object.assign(boundary.state, next) }
  boundary.retry()
  assert.deepEqual(boundary.state, { hasError: false, message: '' })
})

test('the live app wraps the active view in the boundary', () => {
  const app = readFileSync(new URL('../src/App.jsx', import.meta.url), 'utf8')
  assert.match(app, /import ErrorBoundary from '\.\/fleet\/ErrorBoundary\.js'/)
  assert.match(app, /<ErrorBoundary key=\{view\}>\s*<ActiveView/)
})
