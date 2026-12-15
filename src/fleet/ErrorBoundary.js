// Catches a render error below it, so one broken view does not blank the whole app (bug-991).
// Plain JS with createElement, so the Node test runner can import it without a JSX step.
import { Component, createElement } from 'react'

export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, message: '' }
    this.retry = this.retry.bind(this)
  }

  static getDerivedStateFromError(error) {
    const text = typeof error?.message === 'string' && error.message ? error.message
      : typeof error === 'string' && error ? error
      : 'Unknown error'
    return { hasError: true, message: text }
  }

  componentDidCatch(error, info) {
    // The fleet logger is a React context, so it is not reachable from a class boundary.
    console.error('View failed to render:', error, info?.componentStack)
  }

  retry() {
    this.setState({ hasError: false, message: '' })
  }

  render() {
    if (!this.state.hasError) return this.props.children
    return createElement(
      'div',
      { role: 'alert', className: 'fleet-error-boundary', style: { padding: '24px', maxWidth: '640px' } },
      createElement('h2', null, 'This view could not be shown'),
      createElement('p', null, this.state.message),
      createElement('button', { type: 'button', onClick: this.retry }, 'Try again'),
    )
  }
}
