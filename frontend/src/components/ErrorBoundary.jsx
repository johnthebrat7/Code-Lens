import { Component } from 'react';

export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('UI crash:', error, errorInfo);
  }

  handleReset = () => {
    this.setState({ hasError: false, error: null });
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen bg-slate-50 flex items-center justify-center p-8">
          <div className="max-w-md w-full rounded-xl border border-red-200 bg-red-50 p-6">
            <h2 className="text-lg font-bold text-red-900">Something went wrong</h2>
            <p className="text-sm text-red-800 mt-2">
              The UI hit an unexpected error. Reloading usually fixes it.
            </p>
            {this.state.error && (
              <pre className="text-xs mt-3 bg-white border border-red-200 rounded p-2 overflow-auto max-h-48">
                {this.state.error.toString()}
              </pre>
            )}
            <div className="mt-4 flex gap-2">
              <button
                onClick={this.handleReset}
                className="px-3 py-1.5 bg-slate-900 text-white rounded text-sm font-medium hover:bg-slate-700"
              >
                Try again
              </button>
              <button
                onClick={() => window.location.reload()}
                className="px-3 py-1.5 bg-white border border-slate-300 rounded text-sm font-medium hover:bg-slate-50"
              >
                Reload page
              </button>
            </div>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}