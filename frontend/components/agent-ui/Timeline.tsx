'use client';

/**
 * Timeline Component
 *
 * Visual timeline for displaying events, milestones, and roadmap.
 * Part of Layer 2: Agent UI Components (GamePlan)
 *
 * Features:
 * - Vertical timeline layout
 * - Milestone markers
 * - Date labels
 * - Status indicators
 * - Interactive hover states
 */

import React from 'react';
import { Badge } from '../primitives';

export interface TimelineEvent {
  id: string;
  title: string;
  description: string;
  date: string;
  status: 'completed' | 'in-progress' | 'upcoming' | 'overdue';
  category?: string;
  priority?: 'high' | 'medium' | 'low';
}

export interface TimelineProps {
  events: TimelineEvent[];
  variant?: 'default' | 'compact';
  showCategory?: boolean;
  className?: string;
}

export const Timeline: React.FC<TimelineProps> = ({
  events,
  variant = 'default',
  showCategory = true,
  className = '',
}) => {
  /**
   * Get status color
   */
  const getStatusColor = (status: TimelineEvent['status']) => {
    switch (status) {
      case 'completed':
        return 'bg-success';
      case 'in-progress':
        return 'bg-ivy-green';
      case 'upcoming':
        return 'bg-gray-300';
      case 'overdue':
        return 'bg-error';
      default:
        return 'bg-gray-300';
    }
  };

  /**
   * Get status badge variant
   */
  const getStatusBadge = (status: TimelineEvent['status']) => {
    switch (status) {
      case 'completed':
        return 'success' as const;
      case 'in-progress':
        return 'ivy' as const;
      case 'upcoming':
        return 'default' as const;
      case 'overdue':
        return 'error' as const;
      default:
        return 'default' as const;
    }
  };

  /**
   * Format date
   */
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  const isCompact = variant === 'compact';

  return (
    <div className={`relative ${className}`}>
      {/* Timeline line */}
      <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-gray-200" />

      {/* Timeline events */}
      <div className="space-y-6">
        {events.map((event, index) => {
          const statusColor = getStatusColor(event.status);
          const statusBadgeVariant = getStatusBadge(event.status);

          return (
            <div key={event.id} className="relative flex gap-6">
              {/* Marker */}
              <div className="relative flex-shrink-0">
                <div
                  className={`
                    w-8 h-8 rounded-full border-4 border-white shadow-sm
                    ${statusColor}
                    ${event.status === 'in-progress' ? 'ring-4 ring-opacity-20 ring-ivy-green' : ''}
                  `}
                >
                  {event.status === 'completed' && (
                    <div className="flex items-center justify-center h-full">
                      <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20">
                        <path
                          fillRule="evenodd"
                          d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                          clipRule="evenodd"
                        />
                      </svg>
                    </div>
                  )}
                </div>
              </div>

              {/* Content */}
              <div className="flex-1 pb-8">
                <div className="bg-white rounded-lg border border-border-light p-4 shadow-sm hover:shadow-md transition-shadow">
                  {/* Header */}
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1">
                      <h4 className="font-semibold text-gray-900">
                        {event.title}
                      </h4>
                      <p className="text-xs text-gray-500 mt-1">
                        {formatDate(event.date)}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant={statusBadgeVariant} size="sm">
                        {event.status.replace('-', ' ').toUpperCase()}
                      </Badge>
                      {event.priority && (
                        <Badge
                          variant={
                            event.priority === 'high'
                              ? 'error'
                              : event.priority === 'medium'
                              ? 'warning'
                              : 'default'
                          }
                          size="sm"
                        >
                          {event.priority.toUpperCase()}
                        </Badge>
                      )}
                    </div>
                  </div>

                  {/* Description */}
                  {!isCompact && (
                    <p className="text-sm text-gray-600 mb-2">
                      {event.description}
                    </p>
                  )}

                  {/* Category */}
                  {showCategory && event.category && (
                    <div className="mt-2">
                      <span className="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded">
                        {event.category}
                      </span>
                    </div>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

/**
 * TimelineYear Component
 *
 * Groups timeline events by year
 */
export interface TimelineYearProps {
  year: number;
  events: TimelineEvent[];
  className?: string;
}

export const TimelineYear: React.FC<TimelineYearProps> = ({
  year,
  events,
  className = '',
}) => {
  return (
    <div className={className}>
      {/* Year header */}
      <div className="sticky top-0 bg-surface py-3 mb-4 border-b border-border-light z-10">
        <h3 className="text-2xl font-bold text-gray-900">{year}</h3>
        <p className="text-sm text-gray-500">{events.length} milestones</p>
      </div>

      {/* Timeline */}
      <Timeline events={events} />
    </div>
  );
};

export default Timeline;
