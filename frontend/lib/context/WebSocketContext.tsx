'use client';

/**
 * WebSocket Context Provider
 *
 * Real-time communication infrastructure for live updates.
 * Part of Phase 6: Advanced Features
 *
 * Features:
 * - WebSocket connection management
 * - Auto-reconnection with exponential backoff
 * - Event subscription system
 * - Heartbeat/ping-pong
 * - Connection state tracking
 * - Message queuing for offline mode
 */

import React, { createContext, useContext, useEffect, useState, useRef, useCallback } from 'react';
import { trace } from '../trace';

export type WebSocketStatus = 'disconnected' | 'connecting' | 'connected' | 'reconnecting' | 'error';

export interface WebSocketMessage {
  type: string;
  payload: any;
  timestamp?: string;
}

export interface WebSocketContextValue {
  status: WebSocketStatus;
  isConnected: boolean;
  send: (message: WebSocketMessage) => void;
  subscribe: (eventType: string, callback: (payload: any) => void) => () => void;
  reconnect: () => void;
  lastError?: string;
}

const WebSocketContext = createContext<WebSocketContextValue | null>(null);

export interface WebSocketProviderProps {
  children: React.ReactNode;
  url?: string;
  studentId?: string;
  autoConnect?: boolean;
  reconnectInterval?: number;
  maxReconnectAttempts?: number;
}

export const WebSocketProvider: React.FC<WebSocketProviderProps> = ({
  children,
  url,
  studentId,
  autoConnect = true,
  reconnectInterval = 3000,
  maxReconnectAttempts = 5,
}) => {
  const [status, setStatus] = useState<WebSocketStatus>('disconnected');
  const [lastError, setLastError] = useState<string | undefined>();

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const subscribersRef = useRef<Map<string, Set<(payload: any) => void>>>(new Map());
  const messageQueueRef = useRef<WebSocketMessage[]>([]);
  const heartbeatIntervalRef = useRef<NodeJS.Timeout | null>(null);

  // Get WebSocket URL from env or prop
  const wsUrl = url || process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000';
  const fullUrl = studentId ? `${wsUrl}/ws/${studentId}` : `${wsUrl}/ws`;

  // Connect to WebSocket
  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN || wsRef.current?.readyState === WebSocket.CONNECTING) {
      return;
    }

    const traceId = trace.start('websocket_connect', { url: fullUrl });
    setStatus('connecting');

    try {
      const ws = new WebSocket(fullUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('[WebSocket] Connected');
        trace.success(traceId, 'websocket_connect', { url: fullUrl });
        setStatus('connected');
        setLastError(undefined);
        reconnectAttemptsRef.current = 0;

        // Send queued messages
        while (messageQueueRef.current.length > 0) {
          const message = messageQueueRef.current.shift();
          if (message) {
            ws.send(JSON.stringify(message));
          }
        }

        // Start heartbeat
        startHeartbeat();
      };

      ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          console.log('[WebSocket] Message received:', message.type);

          // Handle heartbeat response
          if (message.type === 'pong') {
            return;
          }

          // Notify subscribers
          const callbacks = subscribersRef.current.get(message.type);
          if (callbacks) {
            callbacks.forEach((callback) => {
              try {
                callback(message.payload);
              } catch (error) {
                console.error('[WebSocket] Subscriber callback error:', error);
              }
            });
          }

          // Notify wildcard subscribers
          const wildcardCallbacks = subscribersRef.current.get('*');
          if (wildcardCallbacks) {
            wildcardCallbacks.forEach((callback) => {
              try {
                callback(message);
              } catch (error) {
                console.error('[WebSocket] Wildcard subscriber callback error:', error);
              }
            });
          }
        } catch (error) {
          console.error('[WebSocket] Failed to parse message:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('[WebSocket] Error:', error);
        trace.error(traceId, 'websocket_error', error);
        setStatus('error');
        setLastError('WebSocket connection error');
      };

      ws.onclose = (event) => {
        console.log('[WebSocket] Disconnected:', event.code, event.reason);
        stopHeartbeat();
        setStatus('disconnected');

        // Attempt reconnection if not a clean close
        if (event.code !== 1000 && reconnectAttemptsRef.current < maxReconnectAttempts) {
          scheduleReconnect();
        }
      };
    } catch (error) {
      console.error('[WebSocket] Connection failed:', error);
      trace.error(traceId, 'websocket_connect', error);
      setStatus('error');
      setLastError('Failed to establish WebSocket connection');
      scheduleReconnect();
    }
  }, [fullUrl, maxReconnectAttempts]);

  // Schedule reconnection with exponential backoff
  const scheduleReconnect = useCallback(() => {
    if (reconnectAttemptsRef.current >= maxReconnectAttempts) {
      console.log('[WebSocket] Max reconnection attempts reached');
      setStatus('error');
      setLastError('Failed to reconnect after multiple attempts');
      return;
    }

    const delay = reconnectInterval * Math.pow(2, reconnectAttemptsRef.current);
    console.log(`[WebSocket] Reconnecting in ${delay}ms (attempt ${reconnectAttemptsRef.current + 1}/${maxReconnectAttempts})`);

    setStatus('reconnecting');
    reconnectAttemptsRef.current += 1;

    reconnectTimeoutRef.current = setTimeout(() => {
      connect();
    }, delay);
  }, [connect, reconnectInterval, maxReconnectAttempts]);

  // Start heartbeat
  const startHeartbeat = () => {
    stopHeartbeat();
    heartbeatIntervalRef.current = setInterval(() => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'ping', payload: {} }));
      }
    }, 30000); // Ping every 30 seconds
  };

  // Stop heartbeat
  const stopHeartbeat = () => {
    if (heartbeatIntervalRef.current) {
      clearInterval(heartbeatIntervalRef.current);
      heartbeatIntervalRef.current = null;
    }
  };

  // Send message
  const send = useCallback((message: WebSocketMessage) => {
    const messageWithTimestamp = {
      ...message,
      timestamp: message.timestamp || new Date().toISOString(),
    };

    if (wsRef.current?.readyState === WebSocket.OPEN) {
      const traceId = trace.start('websocket_send', { type: message.type });
      try {
        wsRef.current.send(JSON.stringify(messageWithTimestamp));
        trace.success(traceId, 'websocket_send', { type: message.type });
      } catch (error) {
        trace.error(traceId, 'websocket_send', error);
        console.error('[WebSocket] Failed to send message:', error);
      }
    } else {
      console.log('[WebSocket] Message queued (not connected):', message.type);
      messageQueueRef.current.push(messageWithTimestamp);
    }
  }, []);

  // Subscribe to events
  const subscribe = useCallback((eventType: string, callback: (payload: any) => void) => {
    if (!subscribersRef.current.has(eventType)) {
      subscribersRef.current.set(eventType, new Set());
    }
    subscribersRef.current.get(eventType)!.add(callback);

    console.log(`[WebSocket] Subscribed to: ${eventType}`);

    // Return unsubscribe function
    return () => {
      const callbacks = subscribersRef.current.get(eventType);
      if (callbacks) {
        callbacks.delete(callback);
        if (callbacks.size === 0) {
          subscribersRef.current.delete(eventType);
        }
      }
      console.log(`[WebSocket] Unsubscribed from: ${eventType}`);
    };
  }, []);

  // Reconnect manually
  const reconnect = useCallback(() => {
    console.log('[WebSocket] Manual reconnect requested');
    reconnectAttemptsRef.current = 0;
    if (wsRef.current) {
      wsRef.current.close();
    }
    connect();
  }, [connect]);

  // Auto-connect on mount (only if studentId is provided)
  useEffect(() => {
    if (autoConnect && studentId) {
      connect();
    }

    // Cleanup on unmount
    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      stopHeartbeat();
      if (wsRef.current) {
        wsRef.current.close(1000, 'Component unmounting');
      }
    };
  }, [autoConnect, studentId, connect]);

  const value: WebSocketContextValue = {
    status,
    isConnected: status === 'connected',
    send,
    subscribe,
    reconnect,
    lastError,
  };

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  );
};

// Hook to use WebSocket context
export const useWebSocket = (): WebSocketContextValue => {
  const context = useContext(WebSocketContext);
  if (!context) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
};

export default WebSocketProvider;
