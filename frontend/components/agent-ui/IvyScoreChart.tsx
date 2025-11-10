'use client';

/**
 * IvyScoreChart Component
 *
 * Visual representation of IvyScore with dimension breakdown.
 * Part of Layer 2: Agent UI Components
 *
 * Features:
 * - Overall score display
 * - Dimension breakdown
 * - Historical trend (simplified)
 * - Color-coded performance
 */

import React from 'react';
import { Card, CardHeader, CardBody, Badge } from '../primitives';
import { ProgressBar } from './ProgressBar';

export interface DimensionScore {
  name: string;
  score: number; // 0-10
  weight: number; // percentage contribution
}

export interface IvyScoreData {
  overall: number; // 0-10
  dimensions: DimensionScore[];
  history?: Array<{
    date: string;
    score: number;
  }>;
}

export interface IvyScoreChartProps {
  data: IvyScoreData;
  showDimensions?: boolean;
  showHistory?: boolean;
  className?: string;
}

export const IvyScoreChart: React.FC<IvyScoreChartProps> = ({
  data,
  showDimensions = true,
  showHistory = false,
  className = '',
}) => {
  /**
   * Get color variant based on score
   */
  const getScoreVariant = (score: number): 'error' | 'warning' | 'success' | 'ivy' => {
    if (score >= 8) return 'ivy';
    if (score >= 6) return 'success';
    if (score >= 4) return 'warning';
    return 'error';
  };

  /**
   * Get score label
   */
  const getScoreLabel = (score: number): string => {
    if (score >= 9) return 'Excellent';
    if (score >= 8) return 'Very Good';
    if (score >= 7) return 'Good';
    if (score >= 6) return 'Above Average';
    if (score >= 5) return 'Average';
    if (score >= 4) return 'Below Average';
    return 'Needs Improvement';
  };

  const overallVariant = getScoreVariant(data.overall);
  const scoreLabel = getScoreLabel(data.overall);

  return (
    <Card variant="elevated" className={className}>
      <CardHeader title="IvyScore Analysis" />
      <CardBody>
        <div className="space-y-6">
          {/* Overall score */}
          <div className="text-center">
            <div className="inline-flex flex-col items-center">
              {/* Score circle */}
              <div className="relative w-32 h-32">
                <svg className="w-full h-full transform -rotate-90">
                  {/* Background circle */}
                  <circle
                    cx="64"
                    cy="64"
                    r="56"
                    fill="none"
                    stroke="#E5E7EB"
                    strokeWidth="12"
                  />
                  {/* Progress circle */}
                  <circle
                    cx="64"
                    cy="64"
                    r="56"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="12"
                    strokeLinecap="round"
                    strokeDasharray={`${(data.overall / 10) * 352} 352`}
                    className={`
                      transition-all duration-1000 ease-out
                      ${overallVariant === 'ivy' ? 'text-ivy-green' : ''}
                      ${overallVariant === 'success' ? 'text-success' : ''}
                      ${overallVariant === 'warning' ? 'text-warning' : ''}
                      ${overallVariant === 'error' ? 'text-error' : ''}
                    `}
                  />
                </svg>
                {/* Score text */}
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className="text-center">
                    <div className="text-3xl font-bold text-gray-900">
                      {data.overall.toFixed(1)}
                    </div>
                    <div className="text-xs text-gray-500">/ 10</div>
                  </div>
                </div>
              </div>

              {/* Score label */}
              <div className="mt-4">
                <Badge variant={overallVariant} size="lg">
                  {scoreLabel}
                </Badge>
              </div>
            </div>
          </div>

          {/* Dimension breakdown */}
          {showDimensions && data.dimensions && data.dimensions.length > 0 && (
            <div>
              <h4 className="text-sm font-semibold text-gray-900 mb-4">
                Dimension Breakdown
              </h4>
              <div className="space-y-3">
                {data.dimensions.map((dimension, index) => (
                  <div key={index}>
                    <div className="flex justify-between items-center mb-1.5">
                      <span className="text-sm font-medium text-gray-700">
                        {dimension.name}
                      </span>
                      <div className="flex items-center gap-2">
                        <span className="text-sm text-gray-600">
                          {dimension.score.toFixed(1)}
                        </span>
                        <span className="text-xs text-gray-400">
                          ({dimension.weight}%)
                        </span>
                      </div>
                    </div>
                    <ProgressBar
                      value={dimension.score}
                      max={10}
                      variant={getScoreVariant(dimension.score)}
                      size="sm"
                    />
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Historical trend (simplified) */}
          {showHistory && data.history && data.history.length > 1 && (
            <div>
              <h4 className="text-sm font-semibold text-gray-900 mb-4">
                Score Trend
              </h4>
              <div className="flex items-end justify-between h-24 gap-1">
                {data.history.slice(-10).map((point, index) => {
                  const height = (point.score / 10) * 100;
                  return (
                    <div
                      key={index}
                      className="flex-1 flex flex-col items-center group"
                    >
                      <div
                        className="w-full bg-ivy-green-100 rounded-t transition-all hover:bg-ivy-green-200"
                        style={{ height: `${height}%` }}
                      />
                      <div className="text-xs text-gray-400 mt-1 opacity-0 group-hover:opacity-100 transition-opacity">
                        {point.score.toFixed(1)}
                      </div>
                    </div>
                  );
                })}
              </div>
              <div className="flex justify-between text-xs text-gray-500 mt-2">
                <span>
                  {new Date(data.history[data.history.length - 10]?.date || data.history[0].date).toLocaleDateString()}
                </span>
                <span>Today</span>
              </div>
            </div>
          )}
        </div>
      </CardBody>
    </Card>
  );
};

export default IvyScoreChart;
