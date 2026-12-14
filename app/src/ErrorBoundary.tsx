import { Component, type ReactNode } from 'react';

/** Top-level error boundary (owner bug report 2026-12-13): an error in a view shows a short message and a reload
 *  button instead of a blank page. */
export class ErrorBoundary extends Component<{ children: ReactNode }, { err: string | null }> {
  state = { err: null as string | null };
  static getDerivedStateFromError(e: unknown) { return { err: String((e as Error)?.message ?? e) }; }
  componentDidCatch(e: unknown) { console.error('atlas: view error', e); }
  render() {
    if (!this.state.err) return this.props.children;
    return (
      <div id="app-error" role="alert" style={{ padding: 24, maxWidth: 560 }}>
        <h1 style={{ fontSize: 20 }}>Something went wrong in this view</h1>
        <p className="meta">The atlas hit an error and stopped this view. Reloading the page usually fixes it; the link keeps the date and place.</p>
        <p className="meta"><code>{this.state.err}</code></p>
        <button className="b" onClick={() => location.reload()}>Reload</button>
      </div>
    );
  }
}
