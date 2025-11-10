'use client';

/**
 * AutoScheduler Component
 *
 * AI-powered automatic scheduling with optimization.
 * Part of Phase 6: Advanced Features
 *
 * Features:
 * - AI-powered schedule generation
 * - Optimization based on priorities
 * - Conflict resolution
 * - Schedule suggestions
 * - One-click optimization
 * - Custom constraints
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge, Button } from '../primitives';

export interface SchedulingConstraint {
  id: string;
  type: 'time' | 'duration' | 'frequency' | 'dependency' | 'priority';
  name: string;
  value: any;
  enabled: boolean;
}

export interface ScheduleSuggestion {
  id: string;
  title: string;
  description: string;
  impact: 'high' | 'medium' | 'low';
  timeSlot: string;
  duration: number;
  reasoning: string;
  category: string;
}

export interface OptimizationResult {
  score: number; // 0-100
  improvements: string[];
  warnings: string[];
  scheduledHours: number;
  efficiency: number;
}

export interface AutoSchedulerProps {
  constraints?: SchedulingConstraint[];
  suggestions?: ScheduleSuggestion[];
  currentSchedule?: any[];
  onOptimize?: (constraints: SchedulingConstraint[]) => void;
  onApplySuggestion?: (suggestion: ScheduleSuggestion) => void;
  onUpdateConstraint?: (constraintId: string, enabled: boolean) => void;
  isOptimizing?: boolean;
  optimizationResult?: OptimizationResult;
  className?: string;
}

export const AutoScheduler: React.FC<AutoSchedulerProps> = ({
  constraints = [],
  suggestions = [],
  currentSchedule = [],
  onOptimize,
  onApplySuggestion,
  onUpdateConstraint,
  isOptimizing = false,
  optimizationResult,
  className = '',
}) => {
  const [expandedSuggestion, setExpandedSuggestion] = useState<string | null>(null);

  const getImpactBadge = (impact: ScheduleSuggestion['impact']) => {
    switch (impact) {
      case 'high':
        return { variant: 'success' as const, label: 'High Impact' };
      case 'medium':
        return { variant: 'warning' as const, label: 'Medium Impact' };
      case 'low':
        return { variant: 'info' as const, label: 'Low Impact' };
    }
  };

  const getConstraintIcon = (type: SchedulingConstraint['type']) => {
    switch (type) {
      case 'time':
        return '🕐';
      case 'duration':
        return '⏱️';
      case 'frequency':
        return '🔁';
      case 'dependency':
        return '🔗';
      case 'priority':
        return '⭐';
    }
  };

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Optimization Controls */}
      <Card variant="elevated" className="border-2 border-ivy-green">
        <CardHeader
          title="AI-Powered Schedule Optimization"
          subtitle="Let AI optimize your weekly schedule for maximum efficiency"
          action={
            <Button
              variant="primary"
              onClick={() => onOptimize?.(constraints)}
              loading={isOptimizing}
              disabled={isOptimizing}
            >
              {isOptimizing ? 'Optimizing...' : '✨ Optimize Schedule'}
            </Button>
          }
        />
        <CardBody>
          {optimizationResult && (
            <div className="space-y-4">
              {/* Optimization Score */}
              <div className="grid grid-cols-3 gap-4">
                <div className="text-center p-4 bg-ivy-green-50 rounded-lg">
                  <div className="text-3xl font-bold text-ivy-green">{optimizationResult.score}</div>
                  <div className="text-xs text-gray-600">Optimization Score</div>
                </div>
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <div className="text-3xl font-bold text-blue-600">{optimizationResult.scheduledHours}h</div>
                  <div className="text-xs text-gray-600">Scheduled Hours</div>
                </div>
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <div className="text-3xl font-bold text-purple-600">{optimizationResult.efficiency}%</div>
                  <div className="text-xs text-gray-600">Efficiency</div>
                </div>
              </div>

              {/* Improvements */}
              {optimizationResult.improvements.length > 0 && (
                <div className="p-3 bg-success-50 rounded-lg">
                  <h4 className="text-sm font-semibold text-success-900 mb-2">✓ Improvements Made</h4>
                  <ul className="space-y-1">
                    {optimizationResult.improvements.map((improvement, index) => (
                      <li key={index} className="text-sm text-success-800 flex items-start gap-2">
                        <span className="text-success mt-0.5">•</span>
                        {improvement}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Warnings */}
              {optimizationResult.warnings.length > 0 && (
                <div className="p-3 bg-warning-50 rounded-lg">
                  <h4 className="text-sm font-semibold text-warning-900 mb-2">⚠ Warnings</h4>
                  <ul className="space-y-1">
                    {optimizationResult.warnings.map((warning, index) => (
                      <li key={index} className="text-sm text-warning-800 flex items-start gap-2">
                        <span className="text-warning mt-0.5">•</span>
                        {warning}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {!optimizationResult && (
            <div className="text-center py-6 text-gray-500">
              <svg className="w-12 h-12 mx-auto mb-3 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
                />
              </svg>
              <p className="text-sm">Click "Optimize Schedule" to generate an AI-powered schedule</p>
            </div>
          )}
        </CardBody>
      </Card>

      {/* Scheduling Constraints */}
      <Card variant="default">
        <CardHeader
          title="Scheduling Constraints"
          subtitle="Customize how AI optimizes your schedule"
        />
        <CardBody>
          <div className="space-y-3">
            {constraints.map((constraint) => (
              <div
                key={constraint.id}
                className={`
                  p-3 rounded-lg border transition-colors
                  ${constraint.enabled ? 'bg-white border-ivy-green' : 'bg-gray-50 border-gray-200'}
                `}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3 flex-1">
                    <span className="text-2xl">{getConstraintIcon(constraint.type)}</span>
                    <div>
                      <h4 className="text-sm font-medium text-gray-900">{constraint.name}</h4>
                      <p className="text-xs text-gray-600">Type: {constraint.type}</p>
                    </div>
                  </div>
                  <label className="relative inline-flex items-center cursor-pointer">
                    <input
                      type="checkbox"
                      checked={constraint.enabled}
                      onChange={(e) => onUpdateConstraint?.(constraint.id, e.target.checked)}
                      className="sr-only peer"
                    />
                    <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-ivy-green-100 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-ivy-green" />
                  </label>
                </div>
              </div>
            ))}

            {constraints.length === 0 && (
              <div className="text-center py-6 text-gray-500 text-sm">
                No custom constraints set. Using default optimization settings.
              </div>
            )}
          </div>
        </CardBody>
      </Card>

      {/* AI Suggestions */}
      <Card variant="default">
        <CardHeader
          title="AI Schedule Suggestions"
          subtitle={`${suggestions.length} suggestions to improve your schedule`}
        />
        <CardBody>
          <div className="space-y-3">
            {suggestions.map((suggestion) => {
              const impactBadge = getImpactBadge(suggestion.impact);
              const isExpanded = expandedSuggestion === suggestion.id;

              return (
                <div
                  key={suggestion.id}
                  className="p-4 rounded-lg border border-border-light hover:shadow-md transition-shadow"
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <h4 className="text-sm font-semibold text-gray-900">{suggestion.title}</h4>
                        <Badge variant={impactBadge.variant} size="sm">
                          {impactBadge.label}
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-600">{suggestion.description}</p>
                    </div>
                  </div>

                  <div className="flex items-center gap-4 text-xs text-gray-600 mb-3">
                    <div className="flex items-center gap-1">
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                      {suggestion.timeSlot}
                    </div>
                    <div className="flex items-center gap-1">
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                      </svg>
                      {suggestion.duration}h
                    </div>
                    <Badge variant="default" size="sm">
                      {suggestion.category}
                    </Badge>
                  </div>

                  <div className="flex items-center gap-2">
                    <Button
                      size="sm"
                      variant="primary"
                      onClick={() => onApplySuggestion?.(suggestion)}
                    >
                      Apply Suggestion
                    </Button>
                    <button
                      onClick={() => setExpandedSuggestion(isExpanded ? null : suggestion.id)}
                      className="text-xs text-ivy-green hover:underline"
                    >
                      {isExpanded ? 'Hide' : 'Show'} Reasoning
                    </button>
                  </div>

                  {isExpanded && (
                    <div className="mt-3 p-3 bg-blue-50 rounded border border-blue-200">
                      <h5 className="text-xs font-semibold text-blue-900 mb-1">AI Reasoning</h5>
                      <p className="text-xs text-blue-800">{suggestion.reasoning}</p>
                    </div>
                  )}
                </div>
              );
            })}

            {suggestions.length === 0 && (
              <div className="text-center py-8 text-gray-500">
                <svg className="w-12 h-12 mx-auto mb-3 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
                  />
                </svg>
                <p className="text-sm">No suggestions yet</p>
                <p className="text-xs text-gray-400 mt-1">Run optimization to get AI-powered suggestions</p>
              </div>
            )}
          </div>
        </CardBody>
      </Card>

      {/* How It Works */}
      <Card variant="flat">
        <CardHeader title="How Auto-Scheduling Works" />
        <CardBody>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center p-4">
              <div className="w-12 h-12 bg-ivy-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <span className="text-2xl">🧠</span>
              </div>
              <h4 className="font-semibold text-sm mb-1">AI Analysis</h4>
              <p className="text-xs text-gray-600">
                Analyzes your goals, deadlines, and priorities to understand your needs
              </p>
            </div>
            <div className="text-center p-4">
              <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <span className="text-2xl">⚡</span>
              </div>
              <h4 className="font-semibold text-sm mb-1">Optimization</h4>
              <p className="text-xs text-gray-600">
                Creates optimal schedule balancing efficiency, rest, and goal progress
              </p>
            </div>
            <div className="text-center p-4">
              <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <span className="text-2xl">📅</span>
              </div>
              <h4 className="font-semibold text-sm mb-1">Application</h4>
              <p className="text-xs text-gray-600">
                Apply suggestions with one click or customize before applying
              </p>
            </div>
          </div>
        </CardBody>
      </Card>
    </div>
  );
};

export default AutoScheduler;
