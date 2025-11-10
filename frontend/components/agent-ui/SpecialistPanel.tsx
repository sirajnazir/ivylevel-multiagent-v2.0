'use client';

/**
 * SpecialistPanel Component
 *
 * Specialist agent integration panel for Awards, ECs, and Programs.
 * Part of Layer 3: Orchestration Components
 *
 * Features:
 * - Specialist agent cards
 * - Quick consultation requests
 * - Specialist recommendations
 * - Availability status
 * - Expertise display
 * - Integration with main agents
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge, Button } from '../primitives';

export type SpecialistType = 'awards' | 'ecs' | 'programs';

export interface SpecialistRecommendation {
  id: string;
  title: string;
  description: string;
  category: string;
  priority: 'high' | 'medium' | 'low';
  deadline?: string;
  actionRequired?: string;
}

export interface SpecialistAgent {
  type: SpecialistType;
  name: string;
  shortName: string;
  description: string;
  expertise: string[];
  status: 'available' | 'busy' | 'offline';
  currentTasks?: number;
  totalRecommendations?: number;
  color: string;
}

export interface SpecialistPanelProps {
  specialists?: SpecialistAgent[];
  recommendations?: Record<SpecialistType, SpecialistRecommendation[]>;
  onConsultSpecialist?: (specialistType: SpecialistType) => void;
  onViewRecommendation?: (recommendationId: string) => void;
  onDismissRecommendation?: (recommendationId: string) => void;
  compactMode?: boolean;
  className?: string;
}

const DEFAULT_SPECIALISTS: SpecialistAgent[] = [
  {
    type: 'awards',
    name: 'Awards Specialist',
    shortName: 'AW',
    description: 'Find and apply for competitive awards',
    expertise: ['National Awards', 'Regional Competitions', 'Scholarships', 'Science Fairs'],
    status: 'available',
    currentTasks: 3,
    totalRecommendations: 12,
    color: '#F59E0B',
  },
  {
    type: 'ecs',
    name: 'ECs Specialist',
    shortName: 'EC',
    description: 'Optimize extracurricular activities',
    expertise: ['Leadership Positions', 'Club Development', 'Community Service', 'Impact Metrics'],
    status: 'available',
    currentTasks: 5,
    totalRecommendations: 8,
    color: '#EC4899',
  },
  {
    type: 'programs',
    name: 'Programs Specialist',
    shortName: 'PR',
    description: 'Discover summer programs and opportunities',
    expertise: ['Summer Programs', 'Research Internships', 'Academic Camps', 'Application Strategy'],
    status: 'available',
    currentTasks: 2,
    totalRecommendations: 15,
    color: '#06B6D4',
  },
];

export const SpecialistPanel: React.FC<SpecialistPanelProps> = ({
  specialists = DEFAULT_SPECIALISTS,
  recommendations = {},
  onConsultSpecialist,
  onViewRecommendation,
  onDismissRecommendation,
  compactMode = false,
  className = '',
}) => {
  const [expandedSpecialist, setExpandedSpecialist] = useState<SpecialistType | null>(null);

  const getStatusBadge = (status: SpecialistAgent['status']) => {
    switch (status) {
      case 'available':
        return { variant: 'success' as const, label: 'Available', dot: true };
      case 'busy':
        return { variant: 'warning' as const, label: 'Busy', dot: true };
      case 'offline':
        return { variant: 'default' as const, label: 'Offline', dot: false };
    }
  };

  const getPriorityBadge = (priority: SpecialistRecommendation['priority']) => {
    switch (priority) {
      case 'high':
        return { variant: 'error' as const, label: 'High' };
      case 'medium':
        return { variant: 'warning' as const, label: 'Medium' };
      case 'low':
        return { variant: 'info' as const, label: 'Low' };
    }
  };

  const formatDeadline = (deadline?: string) => {
    if (!deadline) return null;
    const date = new Date(deadline);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  return (
    <div className={`space-y-${compactMode ? '3' : '6'} ${className}`}>
      {/* Specialists Grid */}
      <div className={`grid grid-cols-1 ${compactMode ? 'md:grid-cols-3' : 'lg:grid-cols-3'} gap-4`}>
        {specialists.map((specialist) => {
          const statusBadge = getStatusBadge(specialist.status);
          const isExpanded = expandedSpecialist === specialist.type;
          const specialistRecs = recommendations[specialist.type] || [];

          return (
            <Card
              key={specialist.type}
              variant="elevated"
              className="transition-all hover:shadow-lg"
            >
              <CardHeader
                title={
                  <div className="flex items-center gap-2">
                    <div
                      className={`${compactMode ? 'w-8 h-8 text-xs' : 'w-10 h-10 text-sm'} rounded-full flex items-center justify-center text-white font-bold`}
                      style={{ backgroundColor: specialist.color }}
                    >
                      {specialist.shortName}
                    </div>
                    <div>
                      <div className="font-semibold text-gray-900">{specialist.name}</div>
                      {!compactMode && (
                        <div className="text-xs text-gray-500 font-normal">{specialist.description}</div>
                      )}
                    </div>
                  </div>
                }
                action={
                  <Badge variant={statusBadge.variant} dot={statusBadge.dot}>
                    {statusBadge.label}
                  </Badge>
                }
              />
              <CardBody>
                {/* Stats */}
                <div className="grid grid-cols-2 gap-3 mb-4">
                  <div className="text-center p-2 bg-gray-50 rounded">
                    <div className="text-xl font-bold text-gray-900">{specialist.currentTasks}</div>
                    <div className="text-xs text-gray-600">Active Tasks</div>
                  </div>
                  <div className="text-center p-2 bg-gray-50 rounded">
                    <div className="text-xl font-bold" style={{ color: specialist.color }}>
                      {specialist.totalRecommendations}
                    </div>
                    <div className="text-xs text-gray-600">Recommendations</div>
                  </div>
                </div>

                {/* Expertise */}
                {!compactMode && (
                  <div className="mb-4">
                    <h4 className="text-xs font-semibold text-gray-700 mb-2">Expertise</h4>
                    <div className="flex flex-wrap gap-1">
                      {specialist.expertise.map((skill, index) => (
                        <Badge key={index} variant="default" size="sm">
                          {skill}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                {/* Recent Recommendations */}
                {specialistRecs.length > 0 && (
                  <div className="mb-4">
                    <button
                      onClick={() => setExpandedSpecialist(isExpanded ? null : specialist.type)}
                      className="w-full text-left text-xs font-semibold text-gray-700 mb-2 flex items-center justify-between hover:text-ivy-green transition-colors"
                    >
                      <span>Recent Recommendations ({specialistRecs.length})</span>
                      <svg
                        className={`w-4 h-4 transition-transform ${isExpanded ? 'rotate-180' : ''}`}
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                      </svg>
                    </button>

                    {isExpanded && (
                      <div className="space-y-2">
                        {specialistRecs.slice(0, 3).map((rec) => {
                          const priorityBadge = getPriorityBadge(rec.priority);

                          return (
                            <div key={rec.id} className="p-2 bg-gray-50 rounded border border-gray-200">
                              <div className="flex items-start justify-between mb-1">
                                <h5 className="text-xs font-medium text-gray-900 flex-1">{rec.title}</h5>
                                <Badge variant={priorityBadge.variant} size="sm">
                                  {priorityBadge.label}
                                </Badge>
                              </div>
                              <p className="text-xs text-gray-600 mb-1 line-clamp-2">{rec.description}</p>
                              {rec.deadline && (
                                <div className="text-xs text-gray-500 mb-1">
                                  Deadline: {formatDeadline(rec.deadline)}
                                </div>
                              )}
                              <div className="flex gap-1">
                                <button
                                  onClick={() => onViewRecommendation?.(rec.id)}
                                  className="text-xs text-ivy-green hover:underline"
                                >
                                  View
                                </button>
                                <span className="text-xs text-gray-300">•</span>
                                <button
                                  onClick={() => onDismissRecommendation?.(rec.id)}
                                  className="text-xs text-gray-500 hover:text-gray-700"
                                >
                                  Dismiss
                                </button>
                              </div>
                            </div>
                          );
                        })}
                        {specialistRecs.length > 3 && (
                          <div className="text-center">
                            <button className="text-xs text-ivy-green hover:underline">
                              View all {specialistRecs.length} recommendations
                            </button>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )}

                {/* Action Button */}
                <Button
                  variant={specialist.status === 'available' ? 'primary' : 'outline'}
                  size="sm"
                  fullWidth
                  onClick={() => onConsultSpecialist?.(specialist.type)}
                  disabled={specialist.status === 'offline'}
                >
                  {specialist.status === 'available' ? 'Consult Now' : specialist.status === 'busy' ? 'Request Consultation' : 'Offline'}
                </Button>
              </CardBody>
            </Card>
          );
        })}
      </div>

      {/* Summary Stats */}
      {!compactMode && (
        <Card variant="flat">
          <CardBody>
            <div className="grid grid-cols-3 gap-4 text-center">
              <div>
                <div className="text-2xl font-bold text-gray-900">
                  {specialists.reduce((sum, s) => sum + (s.totalRecommendations || 0), 0)}
                </div>
                <div className="text-xs text-gray-600">Total Recommendations</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-ivy-green">
                  {specialists.filter(s => s.status === 'available').length}
                </div>
                <div className="text-xs text-gray-600">Available Specialists</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-blue-600">
                  {specialists.reduce((sum, s) => sum + (s.currentTasks || 0), 0)}
                </div>
                <div className="text-xs text-gray-600">Active Tasks</div>
              </div>
            </div>
          </CardBody>
        </Card>
      )}
    </div>
  );
};

export default SpecialistPanel;
