'use client';

/**
 * GapAnalysisCard Component
 *
 * Displays gap analysis results with dimension scoring.
 * Part of Layer 2: Agent UI Components
 *
 * Features:
 * - Dimension score visualization
 * - Gap indicators
 * - Recommendations list
 * - Priority levels
 */

import React from 'react';
import { Card, CardHeader, CardBody, Badge } from '../primitives';
import { ProgressBar } from './ProgressBar';

export interface GapDimension {
  name: string;
  current: number; // 0-10
  target: number; // 0-10
  gap: number; // Calculated difference
  priority: 'high' | 'medium' | 'low';
  recommendations: string[];
}

export interface GapAnalysisCardProps {
  dimension: GapDimension;
  className?: string;
}

export const GapAnalysisCard: React.FC<GapAnalysisCardProps> = ({
  dimension,
  className = '',
}) => {
  const gapPercentage = (dimension.gap / 10) * 100;

  // Priority badge variant
  const priorityVariant = {
    high: 'error' as const,
    medium: 'warning' as const,
    low: 'info' as const,
  }[dimension.priority];

  // Progress bar variant based on gap
  const progressVariant = gapPercentage > 50 ? 'error' : gapPercentage > 25 ? 'warning' : 'success';

  return (
    <Card variant="default" className={className}>
      <CardHeader
        title={dimension.name}
        action={
          <Badge variant={priorityVariant} size="sm">
            {dimension.priority.toUpperCase()} PRIORITY
          </Badge>
        }
      />
      <CardBody>
        <div className="space-y-4">
          {/* Score comparison */}
          <div className="grid grid-cols-3 gap-4 text-center">
            <div>
              <div className="text-2xl font-bold text-gray-900">
                {dimension.current.toFixed(1)}
              </div>
              <div className="text-xs text-gray-500">Current</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-error">
                {dimension.gap.toFixed(1)}
              </div>
              <div className="text-xs text-gray-500">Gap</div>
            </div>
            <div>
              <div className="text-2xl font-bold text-success">
                {dimension.target.toFixed(1)}
              </div>
              <div className="text-xs text-gray-500">Target</div>
            </div>
          </div>

          {/* Progress visualization */}
          <div>
            <div className="flex justify-between text-xs text-gray-600 mb-1">
              <span>Progress to Target</span>
              <span>{((dimension.current / dimension.target) * 100).toFixed(0)}%</span>
            </div>
            <ProgressBar
              value={dimension.current}
              max={dimension.target}
              variant={progressVariant}
              size="md"
            />
          </div>

          {/* Recommendations */}
          {dimension.recommendations.length > 0 && (
            <div>
              <h4 className="text-sm font-semibold text-gray-900 mb-2">
                Recommendations
              </h4>
              <ul className="space-y-1.5">
                {dimension.recommendations.map((rec, index) => (
                  <li key={index} className="flex items-start gap-2 text-sm text-gray-700">
                    <span className="text-ivy-green mt-0.5">•</span>
                    <span>{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </CardBody>
    </Card>
  );
};

/**
 * GapAnalysisGrid Component
 *
 * Grid layout for multiple gap analysis cards
 */
export interface GapAnalysisGridProps {
  dimensions: GapDimension[];
  className?: string;
}

export const GapAnalysisGrid: React.FC<GapAnalysisGridProps> = ({
  dimensions,
  className = '',
}) => {
  // Sort by priority: high -> medium -> low
  const sortedDimensions = [...dimensions].sort((a, b) => {
    const priorityOrder = { high: 0, medium: 1, low: 2 };
    return priorityOrder[a.priority] - priorityOrder[b.priority];
  });

  return (
    <div className={`grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 ${className}`}>
      {sortedDimensions.map((dimension, index) => (
        <GapAnalysisCard key={index} dimension={dimension} />
      ))}
    </div>
  );
};

export default GapAnalysisCard;
