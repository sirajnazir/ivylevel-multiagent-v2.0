'use client';

/**
 * NotificationCenter Component
 *
 * Notification management system with toast notifications.
 * Part of Phase 6: Advanced Features
 *
 * Features:
 * - Toast notifications
 * - Notification history
 * - Priority-based sorting
 * - Read/unread tracking
 * - Action buttons
 * - Auto-dismiss
 * - Sound/visual indicators
 */

import React, { useState, useEffect, useCallback } from 'react';
import { Card, CardHeader, CardBody, Badge, Button } from '../primitives';

export type NotificationType = 'info' | 'success' | 'warning' | 'error' | 'agent';

export interface Notification {
  id: string;
  type: NotificationType;
  title: string;
  message: string;
  timestamp: string;
  read: boolean;
  priority?: 'high' | 'medium' | 'low';
  agentType?: string;
  actionLabel?: string;
  actionUrl?: string;
  onAction?: () => void;
  autoDismiss?: boolean;
  dismissAfter?: number; // milliseconds
}

export interface NotificationCenterProps {
  notifications?: Notification[];
  maxVisible?: number;
  position?: 'top-right' | 'top-left' | 'bottom-right' | 'bottom-left';
  onNotificationClick?: (notification: Notification) => void;
  onNotificationDismiss?: (notificationId: string) => void;
  onNotificationAction?: (notificationId: string) => void;
  onMarkAsRead?: (notificationId: string) => void;
  onMarkAllAsRead?: () => void;
  onClearAll?: () => void;
  showHistory?: boolean;
  className?: string;
}

export const NotificationCenter: React.FC<NotificationCenterProps> = ({
  notifications = [],
  maxVisible = 5,
  position = 'top-right',
  onNotificationClick,
  onNotificationDismiss,
  onNotificationAction,
  onMarkAsRead,
  onMarkAllAsRead,
  onClearAll,
  showHistory = false,
  className = '',
}) => {
  const [visibleNotifications, setVisibleNotifications] = useState<Notification[]>([]);
  const [historyExpanded, setHistoryExpanded] = useState(false);

  // Update visible notifications
  useEffect(() => {
    const unread = notifications.filter((n) => !n.read).slice(0, maxVisible);
    setVisibleNotifications(unread);
  }, [notifications, maxVisible]);

  // Auto-dismiss notifications
  useEffect(() => {
    visibleNotifications.forEach((notification) => {
      if (notification.autoDismiss && notification.dismissAfter) {
        const timeout = setTimeout(() => {
          handleDismiss(notification.id);
        }, notification.dismissAfter);

        return () => clearTimeout(timeout);
      }
    });
  }, [visibleNotifications]);

  const handleDismiss = (notificationId: string) => {
    onNotificationDismiss?.(notificationId);
  };

  const handleClick = (notification: Notification) => {
    onNotificationClick?.(notification);
    if (!notification.read) {
      onMarkAsRead?.(notification.id);
    }
  };

  const handleAction = (notification: Notification) => {
    onNotificationAction?.(notification.id);
    notification.onAction?.();
  };

  const getTypeStyles = (type: NotificationType) => {
    switch (type) {
      case 'info':
        return 'bg-blue-50 border-blue-200 text-blue-900';
      case 'success':
        return 'bg-green-50 border-green-200 text-green-900';
      case 'warning':
        return 'bg-yellow-50 border-yellow-200 text-yellow-900';
      case 'error':
        return 'bg-red-50 border-red-200 text-red-900';
      case 'agent':
        return 'bg-ivy-green-50 border-ivy-green-200 text-ivy-green-900';
    }
  };

  const getTypeIcon = (type: NotificationType) => {
    switch (type) {
      case 'info':
        return (
          <svg className="w-5 h-5 text-blue-500" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
              clipRule="evenodd"
            />
          </svg>
        );
      case 'success':
        return (
          <svg className="w-5 h-5 text-success" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
              clipRule="evenodd"
            />
          </svg>
        );
      case 'warning':
        return (
          <svg className="w-5 h-5 text-warning" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
              clipRule="evenodd"
            />
          </svg>
        );
      case 'error':
        return (
          <svg className="w-5 h-5 text-error" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
              clipRule="evenodd"
            />
          </svg>
        );
      case 'agent':
        return (
          <svg className="w-5 h-5 text-ivy-green" fill="currentColor" viewBox="0 0 20 20">
            <path d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" />
          </svg>
        );
    }
  };

  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(diff / 3600000);
    const days = Math.floor(diff / 86400000);

    if (minutes < 1) return 'Just now';
    if (minutes < 60) return `${minutes}m ago`;
    if (hours < 24) return `${hours}h ago`;
    return `${days}d ago`;
  };

  const positionClasses = {
    'top-right': 'top-4 right-4',
    'top-left': 'top-4 left-4',
    'bottom-right': 'bottom-4 right-4',
    'bottom-left': 'bottom-4 left-4',
  };

  const unreadCount = notifications.filter((n) => !n.read).length;

  return (
    <>
      {/* Toast Notifications */}
      <div className={`fixed ${positionClasses[position]} z-50 space-y-3 max-w-sm ${className}`}>
        {visibleNotifications.map((notification) => (
          <div
            key={notification.id}
            className={`
              p-4 rounded-lg border shadow-lg cursor-pointer
              transform transition-all duration-300 ease-in-out
              hover:scale-105 animate-slide-in
              ${getTypeStyles(notification.type)}
            `}
            onClick={() => handleClick(notification)}
          >
            <div className="flex items-start gap-3">
              {/* Icon */}
              <div className="flex-shrink-0 mt-0.5">{getTypeIcon(notification.type)}</div>

              {/* Content */}
              <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between gap-2 mb-1">
                  <h4 className="text-sm font-semibold">{notification.title}</h4>
                  {notification.priority && (
                    <Badge
                      variant={notification.priority === 'high' ? 'error' : notification.priority === 'medium' ? 'warning' : 'info'}
                      size="sm"
                    >
                      {notification.priority}
                    </Badge>
                  )}
                </div>
                <p className="text-sm opacity-90 mb-2">{notification.message}</p>
                <div className="flex items-center justify-between">
                  <span className="text-xs opacity-75">{formatTime(notification.timestamp)}</span>
                  {(notification.actionLabel || notification.actionUrl) && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        handleAction(notification);
                      }}
                      className="text-xs font-medium underline hover:no-underline"
                    >
                      {notification.actionLabel || 'View'}
                    </button>
                  )}
                </div>
              </div>

              {/* Dismiss Button */}
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  handleDismiss(notification.id);
                }}
                className="flex-shrink-0 opacity-50 hover:opacity-100 transition-opacity"
              >
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    fillRule="evenodd"
                    d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
                    clipRule="evenodd"
                  />
                </svg>
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Notification History Panel */}
      {showHistory && (
        <Card variant="default" className="max-w-2xl">
          <CardHeader
            title="Notifications"
            subtitle={`${unreadCount} unread`}
            action={
              <div className="flex items-center gap-2">
                {unreadCount > 0 && (
                  <Button size="sm" variant="ghost" onClick={onMarkAllAsRead}>
                    Mark all as read
                  </Button>
                )}
                <Button size="sm" variant="outline" onClick={onClearAll}>
                  Clear all
                </Button>
              </div>
            }
          />
          <CardBody>
            {notifications.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                <svg className="w-12 h-12 mx-auto mb-3 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"
                  />
                </svg>
                <p className="text-sm">No notifications yet</p>
              </div>
            ) : (
              <div className="space-y-2">
                {notifications.map((notification) => (
                  <div
                    key={notification.id}
                    className={`
                      p-3 rounded-lg border cursor-pointer transition-colors
                      ${notification.read ? 'bg-white border-gray-200' : 'bg-blue-50 border-blue-200'}
                      hover:shadow-md
                    `}
                    onClick={() => handleClick(notification)}
                  >
                    <div className="flex items-start gap-3">
                      {!notification.read && (
                        <div className="w-2 h-2 bg-blue-500 rounded-full mt-2 flex-shrink-0" />
                      )}
                      <div className="flex-1 min-w-0">
                        <div className="flex items-start justify-between gap-2 mb-1">
                          <h5 className="text-sm font-medium text-gray-900">{notification.title}</h5>
                          <span className="text-xs text-gray-500">{formatTime(notification.timestamp)}</span>
                        </div>
                        <p className="text-sm text-gray-600">{notification.message}</p>
                        {notification.actionLabel && (
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              handleAction(notification);
                            }}
                            className="text-xs text-ivy-green hover:underline mt-1"
                          >
                            {notification.actionLabel}
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardBody>
        </Card>
      )}
    </>
  );
};

export default NotificationCenter;
