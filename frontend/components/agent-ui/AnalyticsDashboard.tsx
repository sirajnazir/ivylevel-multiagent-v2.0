'use client';

/**
 * AnalyticsDashboard Component
 *
 * Comprehensive analytics and insights dashboard.
 * Part of Phase 6: Advanced Features
 *
 * Features:
 * - IvyScore trends over time
 * - Activity heatmap
 * - Goal completion rates
 * - Time investment breakdown
 * - Competitive benchmarking
 * - Performance insights
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge } from '../primitives';
import { ProgressBar } from './ProgressBar';

export interface IvyScoreTrend {
  date: string;
  score: number;
  change: number;
}

export interface ActivityDay {
  date: string;
  hours: number;
  categories: Record<string, number>;
}

export interface GoalMetrics {
  category: string;
  total: number;
  completed: number;
  onTrack: number;
  behind: number;
}

export interface BenchmarkData {
  metric: string;
  yourValue: number;
  average: number;
  topPercentile: number;
  unit: string;
}

export interface AnalyticsDashboardProps {
  ivyScoreTrends?: IvyScoreTrend[];
  activityData?: ActivityDay[];
  goalMetrics?: GoalMetrics[];
  benchmarks?: BenchmarkData[];
  timeRange?: '7d' | '30d' | '90d' | '1y';
  onTimeRangeChange?: (range: '7d' | '30d' | '90d' | '1y') => void;
  className?: string;
}

export const AnalyticsDashboard: React.FC<AnalyticsDashboardProps> = ({
  ivyScoreTrends = [],
  activityData = [],
  goalMetrics = [],
  benchmarks = [],
  timeRange = '30d',
  onTimeRangeChange,
  className = '',
}) => {
  const [selectedMetric, setSelectedMetric] = useState<string | null>(null);

  // Calculate current IvyScore and change
  const currentScore = ivyScoreTrends[ivyScoreTrends.length - 1]?.score || 0;
  const scoreChange = ivyScoreTrends[ivyScoreTrends.length - 1]?.change || 0;

  // Calculate total hours from activity
  const totalHours = activityData.reduce((sum, day) => sum + day.hours, 0);
  const avgHoursPerDay = activityData.length > 0 ? totalHours / activityData.length : 0;

  // Get max hours for heatmap scaling
  const maxHours = Math.max(...activityData.map((d) => d.hours), 1);

  // Render heatmap cell
  const getHeatmapColor = (hours: number) => {
    const intensity = hours / maxHours;
    if (intensity === 0) return 'bg-gray-100';
    if (intensity < 0.2) return 'bg-green-100';
    if (intensity < 0.4) return 'bg-green-200';
    if (intensity < 0.6) return 'bg-green-300';
    if (intensity < 0.8) return 'bg-green-400';
    return 'bg-green-500';
  };

  // Format date for display
  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Header with Time Range Selector */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Analytics Dashboard</h2>
          <p className="text-sm text-gray-600">Comprehensive insights into your college prep journey</p>
        </div>
        <div className="flex gap-2">
          {(['7d', '30d', '90d', '1y'] as const).map((range) => (
            <button
              key={range}
              onClick={() => onTimeRangeChange?.(range)}
              className={`
                px-3 py-1 text-sm rounded-lg transition-colors
                ${
                  timeRange === range
                    ? 'bg-ivy-green text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }
              `}
            >
              {range === '7d' && '7 Days'}
              {range === '30d' && '30 Days'}
              {range === '90d' && '90 Days'}
              {range === '1y' && '1 Year'}
            </button>
          ))}
        </div>
      </div>

      {/* IvyScore Trend */}
      <Card variant="elevated">
        <CardHeader
          title="IvyScore Trend"
          subtitle="Your profile strength over time"
          action={
            <div className="flex items-center gap-2">
              <div className="text-3xl font-bold text-ivy-green">{currentScore.toFixed(1)}</div>
              <Badge variant={scoreChange >= 0 ? 'success' : 'error'}>
                {scoreChange >= 0 ? '+' : ''}
                {scoreChange.toFixed(1)}
              </Badge>
            </div>
          }
        />
        <CardBody>
          {/* Simple line chart visualization */}
          <div className="h-48 flex items-end justify-between gap-1">
            {ivyScoreTrends.map((trend, index) => {
              const height = (trend.score / 10) * 100;
              return (
                <div key={index} className="flex-1 flex flex-col items-center gap-1">
                  <div
                    className="w-full bg-ivy-green rounded-t transition-all hover:bg-ivy-green-dark cursor-pointer"
                    style={{ height: `${height}%` }}
                    title={`${formatDate(trend.date)}: ${trend.score.toFixed(1)}`}
                  />
                  {index % Math.ceil(ivyScoreTrends.length / 5) === 0 && (
                    <span className="text-xs text-gray-500">{formatDate(trend.date)}</span>
                  )}
                </div>
              );
            })}
          </div>
        </CardBody>
      </Card>

      {/* Activity Heatmap */}
      <Card variant="default">
        <CardHeader
          title="Activity Heatmap"
          subtitle={`${totalHours.toFixed(0)} total hours • ${avgHoursPerDay.toFixed(1)} hours/day avg`}
        />
        <CardBody>
          <div className="grid grid-cols-7 gap-2">
            {activityData.slice(-49).map((day, index) => (
              <div
                key={index}
                className={`
                  aspect-square rounded ${getHeatmapColor(day.hours)}
                  flex items-center justify-center text-xs font-medium
                  cursor-pointer transition-all hover:ring-2 hover:ring-ivy-green
                `}
                title={`${formatDate(day.date)}: ${day.hours}h`}
              >
                {day.hours > 0 && <span className="text-gray-700">{day.hours}</span>}
              </div>
            ))}
          </div>
          <div className="flex items-center justify-between mt-4 text-xs text-gray-600">
            <span>Less</span>
            <div className="flex gap-1">
              <div className="w-4 h-4 bg-gray-100 rounded" />
              <div className="w-4 h-4 bg-green-100 rounded" />
              <div className="w-4 h-4 bg-green-200 rounded" />
              <div className="w-4 h-4 bg-green-300 rounded" />
              <div className="w-4 h-4 bg-green-400 rounded" />
              <div className="w-4 h-4 bg-green-500 rounded" />
            </div>
            <span>More</span>
          </div>
        </CardBody>
      </Card>

      {/* Goal Metrics */}
      <Card variant="default">
        <CardHeader title="Goal Completion by Category" />
        <CardBody>
          <div className="space-y-4">
            {goalMetrics.map((metric) => {
              const completionRate = (metric.completed / metric.total) * 100;
              const onTrackRate = (metric.onTrack / metric.total) * 100;

              return (
                <div key={metric.category}>
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-3">
                      <h4 className="font-medium text-gray-900">{metric.category}</h4>
                      <div className="flex items-center gap-2 text-xs text-gray-600">
                        <span>{metric.completed} completed</span>
                        <span>•</span>
                        <span>{metric.onTrack} on track</span>
                        <span>•</span>
                        <span className="text-error">{metric.behind} behind</span>
                      </div>
                    </div>
                    <Badge variant={completionRate >= 80 ? 'success' : completionRate >= 60 ? 'warning' : 'error'}>
                      {completionRate.toFixed(0)}%
                    </Badge>
                  </div>
                  <div className="flex gap-2">
                    <div className="flex-1">
                      <ProgressBar value={completionRate} max={100} variant="success" size="sm" />
                    </div>
                    <div className="flex-1">
                      <ProgressBar value={onTrackRate} max={100} variant="info" size="sm" />
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </CardBody>
      </Card>

      {/* Competitive Benchmarking */}
      <Card variant="elevated">
        <CardHeader
          title="Competitive Benchmarking"
          subtitle="How you compare to peers targeting similar schools"
        />
        <CardBody>
          <div className="space-y-6">
            {benchmarks.map((benchmark) => {
              const percentVsAverage = ((benchmark.yourValue - benchmark.average) / benchmark.average) * 100;
              const percentVsTop = ((benchmark.yourValue - benchmark.topPercentile) / benchmark.topPercentile) * 100;

              return (
                <div key={benchmark.metric}>
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="font-medium text-gray-900">{benchmark.metric}</h4>
                    <div className="text-right">
                      <div className="text-2xl font-bold text-ivy-green">
                        {benchmark.yourValue}
                        {benchmark.unit}
                      </div>
                      <div className="text-xs text-gray-600">Your value</div>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="p-3 bg-gray-50 rounded">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-xs text-gray-600">vs. Average</span>
                        <Badge variant={percentVsAverage >= 0 ? 'success' : 'warning'} size="sm">
                          {percentVsAverage >= 0 ? '+' : ''}
                          {percentVsAverage.toFixed(0)}%
                        </Badge>
                      </div>
                      <div className="text-lg font-semibold text-gray-900">
                        {benchmark.average}
                        {benchmark.unit}
                      </div>
                    </div>

                    <div className="p-3 bg-gray-50 rounded">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-xs text-gray-600">vs. Top 10%</span>
                        <Badge variant={percentVsTop >= 0 ? 'success' : 'error'} size="sm">
                          {percentVsTop >= 0 ? '+' : ''}
                          {percentVsTop.toFixed(0)}%
                        </Badge>
                      </div>
                      <div className="text-lg font-semibold text-gray-900">
                        {benchmark.topPercentile}
                        {benchmark.unit}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </CardBody>
      </Card>

      {/* Key Insights */}
      <Card variant="flat">
        <CardHeader title="Key Insights" />
        <CardBody>
          <div className="space-y-3">
            {scoreChange > 0 && (
              <div className="flex items-start gap-3 p-3 bg-success-50 rounded-lg">
                <svg className="w-5 h-5 text-success mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                    clipRule="evenodd"
                  />
                </svg>
                <div>
                  <p className="font-medium text-success-900">IvyScore Improving</p>
                  <p className="text-sm text-success-800">
                    Your IvyScore increased by {scoreChange.toFixed(1)} points. Keep up the great work!
                  </p>
                </div>
              </div>
            )}

            {avgHoursPerDay < 3 && (
              <div className="flex items-start gap-3 p-3 bg-warning-50 rounded-lg">
                <svg className="w-5 h-5 text-warning mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                  <path
                    fillRule="evenodd"
                    d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                    clipRule="evenodd"
                  />
                </svg>
                <div>
                  <p className="font-medium text-warning-900">Low Activity</p>
                  <p className="text-sm text-warning-800">
                    You're averaging {avgHoursPerDay.toFixed(1)} hours/day. Consider increasing time investment for better outcomes.
                  </p>
                </div>
              </div>
            )}

            <div className="flex items-start gap-3 p-3 bg-blue-50 rounded-lg">
              <svg className="w-5 h-5 text-blue-600 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path
                  fillRule="evenodd"
                  d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                  clipRule="evenodd"
                />
              </svg>
              <div>
                <p className="font-medium text-blue-900">Recommendation</p>
                <p className="text-sm text-blue-800">
                  Focus on completing goals in categories where you're behind schedule to maintain momentum.
                </p>
              </div>
            </div>
          </div>
        </CardBody>
      </Card>
    </div>
  );
};

export default AnalyticsDashboard;
