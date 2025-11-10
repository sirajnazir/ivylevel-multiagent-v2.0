'use client';

/**
 * ProgressTracker Component
 *
 * Visual progress dashboard for tracking goals, milestones, and metrics.
 * Part of Layer 2: Agent UI Components (Execution)
 *
 * Features:
 * - Goal progress visualization
 * - Weekly/monthly trends
 * - Streak tracking
 * - Completion statistics
 * - Performance metrics
 * - Visual charts and graphs
 */

import React from 'react';
import { Card, CardHeader, CardBody, Badge } from '../primitives';
import { ProgressBar } from './ProgressBar';

export interface ProgressMetric {
  id: string;
  label: string;
  current: number;
  target: number;
  unit: string;
  trend?: 'up' | 'down' | 'stable';
  trendValue?: number;
}

export interface StreakData {
  current: number;
  longest: number;
  lastUpdated: string;
}

export interface WeeklyProgress {
  week: string; // ISO date string of Monday
  goalsCompleted: number;
  goalsPlanned: number;
  hoursWorked: number;
  mood: number;
}

export interface ProgressTrackerProps {
  metrics?: ProgressMetric[];
  streak?: StreakData;
  weeklyData?: WeeklyProgress[];
  totalGoals?: number;
  completedGoals?: number;
  totalMilestones?: number;
  completedMilestones?: number;
  showTrends?: boolean;
  showStreak?: boolean;
  className?: string;
}

export const ProgressTracker: React.FC<ProgressTrackerProps> = ({
  metrics = [],
  streak,
  weeklyData = [],
  totalGoals = 0,
  completedGoals = 0,
  totalMilestones = 0,
  completedMilestones = 0,
  showTrends = true,
  showStreak = true,
  className = '',
}) => {
  const goalCompletionRate = totalGoals > 0 ? (completedGoals / totalGoals) * 100 : 0;
  const milestoneCompletionRate = totalMilestones > 0 ? (completedMilestones / totalMilestones) * 100 : 0;

  // Calculate average weekly metrics
  const avgWeeklyGoals =
    weeklyData.length > 0
      ? weeklyData.reduce((sum, w) => sum + w.goalsCompleted, 0) / weeklyData.length
      : 0;

  const avgWeeklyHours =
    weeklyData.length > 0 ? weeklyData.reduce((sum, w) => sum + w.hoursWorked, 0) / weeklyData.length : 0;

  const avgMood =
    weeklyData.length > 0 ? weeklyData.reduce((sum, w) => sum + w.mood, 0) / weeklyData.length : 0;

  // Get trend icon
  const getTrendIcon = (trend?: 'up' | 'down' | 'stable') => {
    switch (trend) {
      case 'up':
        return (
          <svg className="w-4 h-4 text-success" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M12 7a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0V8.414l-4.293 4.293a1 1 0 01-1.414 0L8 10.414l-4.293 4.293a1 1 0 01-1.414-1.414l5-5a1 1 0 011.414 0L11 10.586 14.586 7H12z"
              clipRule="evenodd"
            />
          </svg>
        );
      case 'down':
        return (
          <svg className="w-4 h-4 text-error" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M12 13a1 1 0 100 2h5a1 1 0 001-1V9a1 1 0 10-2 0v2.586l-4.293-4.293a1 1 0 00-1.414 0L8 9.586 3.707 5.293a1 1 0 00-1.414 1.414l5 5a1 1 0 001.414 0L11 9.414 14.586 13H12z"
              clipRule="evenodd"
            />
          </svg>
        );
      case 'stable':
        return (
          <svg className="w-4 h-4 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
            <path
              fillRule="evenodd"
              d="M3 10a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z"
              clipRule="evenodd"
            />
          </svg>
        );
      default:
        return null;
    }
  };

  // Format week label
  const formatWeek = (weekStr: string) => {
    const date = new Date(weekStr);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Overall Progress */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Goals Progress */}
        <Card variant="elevated">
          <CardHeader title="Goals Progress" />
          <CardBody>
            <div className="text-center mb-4">
              <div className="text-4xl font-bold text-ivy-green">
                {completedGoals}/{totalGoals}
              </div>
              <div className="text-sm text-gray-600">Goals Completed</div>
            </div>
            <ProgressBar value={goalCompletionRate} max={100} variant="ivy" showLabel />
          </CardBody>
        </Card>

        {/* Milestones Progress */}
        <Card variant="elevated">
          <CardHeader title="Milestones Progress" />
          <CardBody>
            <div className="text-center mb-4">
              <div className="text-4xl font-bold text-success">
                {completedMilestones}/{totalMilestones}
              </div>
              <div className="text-sm text-gray-600">Milestones Reached</div>
            </div>
            <ProgressBar value={milestoneCompletionRate} max={100} variant="success" showLabel />
          </CardBody>
        </Card>
      </div>

      {/* Streak Tracker */}
      {showStreak && streak && (
        <Card variant="elevated">
          <CardHeader title="Consistency Streak" />
          <CardBody>
            <div className="grid grid-cols-2 gap-6 text-center">
              <div>
                <div className="text-5xl mb-2">🔥</div>
                <div className="text-3xl font-bold text-orange-500">{streak.current}</div>
                <div className="text-sm text-gray-600">Current Streak (days)</div>
              </div>
              <div>
                <div className="text-5xl mb-2">🏆</div>
                <div className="text-3xl font-bold text-academic-gold">{streak.longest}</div>
                <div className="text-sm text-gray-600">Longest Streak (days)</div>
              </div>
            </div>
            <div className="mt-4 text-center text-xs text-gray-500">
              Last updated: {new Date(streak.lastUpdated).toLocaleDateString()}
            </div>
          </CardBody>
        </Card>
      )}

      {/* Performance Metrics */}
      {metrics.length > 0 && (
        <Card variant="default">
          <CardHeader title="Performance Metrics" />
          <CardBody>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {metrics.map((metric) => {
                const progress = (metric.current / metric.target) * 100;
                const isOnTrack = progress >= 75;

                return (
                  <div key={metric.id} className="space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium text-gray-700">{metric.label}</span>
                      {metric.trend && (
                        <div className="flex items-center gap-1">
                          {getTrendIcon(metric.trend)}
                          {metric.trendValue !== undefined && (
                            <span
                              className={`text-xs ${
                                metric.trend === 'up'
                                  ? 'text-success'
                                  : metric.trend === 'down'
                                  ? 'text-error'
                                  : 'text-gray-500'
                              }`}
                            >
                              {metric.trendValue > 0 ? '+' : ''}
                              {metric.trendValue}%
                            </span>
                          )}
                        </div>
                      )}
                    </div>
                    <div className="flex items-baseline gap-2">
                      <span className="text-2xl font-bold text-gray-900">{metric.current}</span>
                      <span className="text-sm text-gray-500">
                        / {metric.target} {metric.unit}
                      </span>
                    </div>
                    <ProgressBar
                      value={progress}
                      max={100}
                      variant={isOnTrack ? 'success' : 'warning'}
                      size="sm"
                    />
                  </div>
                );
              })}
            </div>
          </CardBody>
        </Card>
      )}

      {/* Weekly Trends */}
      {showTrends && weeklyData.length > 0 && (
        <Card variant="default">
          <CardHeader title="Weekly Trends" subtitle={`Last ${weeklyData.length} weeks`} />
          <CardBody>
            {/* Summary Stats */}
            <div className="grid grid-cols-3 gap-4 mb-6">
              <div className="text-center p-4 bg-ivy-green-50 rounded-lg">
                <div className="text-2xl font-bold text-ivy-green">{avgWeeklyGoals.toFixed(1)}</div>
                <div className="text-xs text-gray-600">Avg Goals/Week</div>
              </div>
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <div className="text-2xl font-bold text-blue-600">{avgWeeklyHours.toFixed(1)}</div>
                <div className="text-xs text-gray-600">Avg Hours/Week</div>
              </div>
              <div className="text-center p-4 bg-yellow-50 rounded-lg">
                <div className="text-2xl font-bold text-yellow-600">
                  {avgMood === 1 && '😔'}
                  {avgMood > 1 && avgMood <= 2 && '😕'}
                  {avgMood > 2 && avgMood <= 3 && '😐'}
                  {avgMood > 3 && avgMood <= 4 && '😊'}
                  {avgMood > 4 && '😄'}
                </div>
                <div className="text-xs text-gray-600">Avg Mood</div>
              </div>
            </div>

            {/* Weekly Chart */}
            <div className="space-y-3">
              {weeklyData.map((week, index) => {
                const completionRate =
                  week.goalsPlanned > 0 ? (week.goalsCompleted / week.goalsPlanned) * 100 : 0;

                return (
                  <div key={week.week} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-medium text-gray-700">Week of {formatWeek(week.week)}</span>
                      <div className="flex items-center gap-3">
                        <span className="text-gray-600">
                          {week.goalsCompleted}/{week.goalsPlanned} goals
                        </span>
                        <span className="text-gray-600">{week.hoursWorked}h</span>
                        <Badge variant={completionRate >= 80 ? 'success' : completionRate >= 60 ? 'warning' : 'error'} size="sm">
                          {completionRate.toFixed(0)}%
                        </Badge>
                      </div>
                    </div>
                    <ProgressBar
                      value={completionRate}
                      max={100}
                      variant={completionRate >= 80 ? 'success' : completionRate >= 60 ? 'warning' : 'error'}
                      size="sm"
                    />
                  </div>
                );
              })}
            </div>
          </CardBody>
        </Card>
      )}
    </div>
  );
};

export default ProgressTracker;
