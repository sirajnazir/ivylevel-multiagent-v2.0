'use client';

/**
 * ErrorBoundary Component
 *
 * Global error boundary for graceful error handling.
 * Part of Phase 7: Polish & Testing
 *
 * Features:
 * - Catches React errors
 * - Displays user-friendly error UI
 * - Logs errors to console
 * - Provides reset functionality
 * - Production-ready error handling
 */

import React, { Component, ReactNode } from 'react';
import { Card, CardHeader, CardBody, Button } from '../primitives';

interface ErrorBoundaryProps {
  children: ReactNode;
  fallback?: ReactNode;
}

interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
  errorInfo: React.ErrorInfo | null;
}

export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
      errorInfo: null,
    };
  }

  static getDerivedStateFromError(error: Error): Partial<ErrorBoundaryState> {
    return { hasError: true };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('ErrorBoundary caught an error:', error, errorInfo);
    this.setState({
      error,
      errorInfo,
    });

    // TODO: Send error to logging service in production
    // logErrorToService(error, errorInfo);
  }

  handleReset = () => {
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null,
    });
  };

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      return (
        <div className="min-h-screen flex items-center justify-center p-4 bg-gray-50">
          <Card variant="elevated" className="max-w-2xl w-full">
            <CardHeader title="Something went wrong" />
            <CardBody>
              <div className="space-y-4">
                <div className="text-center py-6">
                  <div className="text-6xl mb-4">😢</div>
                  <p className="text-gray-600 mb-4">
                    We're sorry, but something unexpected happened. Our team has been notified.
                  </p>
                </div>

                {process.env.NODE_ENV === 'development' && this.state.error && (
                  <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
                    <h4 className="font-semibold text-red-900 mb-2">Error Details (Development Only)</h4>
                    <pre className="text-xs text-red-800 overflow-auto max-h-48">
                      {this.state.error.toString()}
                      {this.state.errorInfo?.componentStack}
                    </pre>
                  </div>
                )}

                <div className="flex gap-3 justify-center">
                  <Button variant="primary" onClick={this.handleReset}>
                    Try Again
                  </Button>
                  <Button variant="outline" onClick={() => window.location.href = '/'}>
                    Go to Homepage
                  </Button>
                </div>
              </div>
            </CardBody>
          </Card>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
