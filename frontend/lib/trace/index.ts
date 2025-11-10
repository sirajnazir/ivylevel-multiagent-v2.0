/**
 * Trace Logging Library
 *
 * Comprehensive tracing system for all operations in the IvyLevel platform.
 * Per CLAUDE.md Frontend Rule: ALL operations must be traced.
 *
 * Trace Types:
 * - API requests/responses
 * - Agent interactions
 * - Intelligence executions
 * - User actions
 * - Navigation events
 * - WebSocket messages
 */

export interface TraceMetadata {
  [key: string]: any;
}

export interface TraceEvent {
  traceId: string;
  operation: string;
  type: 'start' | 'success' | 'error' | 'info';
  timestamp: string;
  metadata?: TraceMetadata;
  error?: any;
  duration?: number;
}

export interface IntelligenceTraceEvent extends TraceEvent {
  intelligenceType: string;
  studentId?: string;
  context?: any;
  result?: any;
}

class TraceLogger {
  private traces: Map<string, { startTime: number; operation: string }> = new Map();
  private enableConsole: boolean;
  private enableBackend: boolean;
  private traceLevel: string;

  constructor() {
    this.enableConsole = process.env.NEXT_PUBLIC_TRACE_TO_CONSOLE === 'true';
    this.enableBackend = process.env.NEXT_PUBLIC_TRACE_TO_BACKEND === 'true';
    this.traceLevel = process.env.NEXT_PUBLIC_TRACE_LEVEL || 'info';
  }

  /**
   * Generate a unique trace ID
   */
  private generateTraceId(): string {
    return `trace_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * Format trace event for logging
   */
  private formatTrace(event: TraceEvent): string {
    return JSON.stringify(event, null, 2);
  }

  /**
   * Log to console if enabled
   */
  private logToConsole(event: TraceEvent) {
    if (!this.enableConsole) return;

    const prefix = `[TRACE:${event.type.toUpperCase()}]`;
    const message = `${prefix} ${event.operation}`;

    switch (event.type) {
      case 'start':
        console.log(message, event.metadata);
        break;
      case 'success':
        console.log(`${message} ✅`, event.metadata);
        break;
      case 'error':
        console.error(`${message} ❌`, event.error, event.metadata);
        break;
      case 'info':
        console.info(message, event.metadata);
        break;
    }
  }

  /**
   * Send trace to backend if enabled
   */
  private async sendToBackend(event: TraceEvent) {
    if (!this.enableBackend) return;

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL;
      await fetch(`${apiUrl}/api/traces`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(event),
      });
    } catch (error) {
      // Silently fail - don't create infinite trace loops
      if (this.enableConsole) {
        console.warn('[TRACE] Failed to send to backend:', error);
      }
    }
  }

  /**
   * Start a trace operation
   */
  start(operation: string, metadata?: TraceMetadata): string {
    const traceId = this.generateTraceId();
    const startTime = Date.now();

    this.traces.set(traceId, { startTime, operation });

    const event: TraceEvent = {
      traceId,
      operation,
      type: 'start',
      timestamp: new Date().toISOString(),
      metadata,
    };

    this.logToConsole(event);
    this.sendToBackend(event);

    return traceId;
  }

  /**
   * Mark a trace as successful
   */
  success(traceId: string, metadata?: TraceMetadata) {
    const trace = this.traces.get(traceId);
    if (!trace) {
      console.warn(`[TRACE] Unknown trace ID: ${traceId}`);
      return;
    }

    const duration = Date.now() - trace.startTime;
    this.traces.delete(traceId);

    const event: TraceEvent = {
      traceId,
      operation: trace.operation,
      type: 'success',
      timestamp: new Date().toISOString(),
      metadata,
      duration,
    };

    this.logToConsole(event);
    this.sendToBackend(event);
  }

  /**
   * Mark a trace as failed
   */
  error(traceId: string, error: any, metadata?: TraceMetadata) {
    const trace = this.traces.get(traceId);
    if (!trace) {
      console.warn(`[TRACE] Unknown trace ID: ${traceId}`);
      return;
    }

    const duration = Date.now() - trace.startTime;
    this.traces.delete(traceId);

    const event: TraceEvent = {
      traceId,
      operation: trace.operation,
      type: 'error',
      timestamp: new Date().toISOString(),
      metadata,
      error: {
        message: error?.message || String(error),
        stack: error?.stack,
        ...error,
      },
      duration,
    };

    this.logToConsole(event);
    this.sendToBackend(event);
  }

  /**
   * Log an info event (no start/end tracking)
   */
  info(operation: string, metadata?: TraceMetadata) {
    const traceId = this.generateTraceId();

    const event: TraceEvent = {
      traceId,
      operation,
      type: 'info',
      timestamp: new Date().toISOString(),
      metadata,
    };

    this.logToConsole(event);
    this.sendToBackend(event);
  }

  /**
   * Trace an intelligence execution
   */
  intelligence(
    intelligenceType: string,
    operation: string,
    metadata: {
      studentId?: string;
      context?: any;
      result?: any;
      [key: string]: any;
    }
  ): string {
    const traceId = this.generateTraceId();
    const startTime = Date.now();

    this.traces.set(traceId, { startTime, operation: `[${intelligenceType}] ${operation}` });

    const event: IntelligenceTraceEvent = {
      traceId,
      operation: `[${intelligenceType}] ${operation}`,
      type: 'start',
      timestamp: new Date().toISOString(),
      intelligenceType,
      ...metadata,
    };

    this.logToConsole(event);
    this.sendToBackend(event);

    return traceId;
  }

  /**
   * Trace a user action
   */
  userAction(action: string, metadata?: TraceMetadata) {
    this.info(`[USER_ACTION] ${action}`, metadata);
  }

  /**
   * Trace a navigation event
   */
  navigation(from: string, to: string, metadata?: TraceMetadata) {
    this.info('[NAVIGATION]', { from, to, ...metadata });
  }

  /**
   * Trace a WebSocket message
   */
  websocket(event: 'connect' | 'disconnect' | 'message' | 'error', metadata?: TraceMetadata) {
    this.info(`[WEBSOCKET:${event.toUpperCase()}]`, metadata);
  }
}

// Export singleton instance
export const trace = new TraceLogger();

// Export class for testing
export { TraceLogger };
