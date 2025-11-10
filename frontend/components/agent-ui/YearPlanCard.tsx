'use client';

/**
 * YearPlanCard Component
 *
 * Card displaying year-by-year plan with goals and milestones.
 * Part of Layer 2: Agent UI Components (GamePlan)
 *
 * Features:
 * - Year overview
 * - Key goals
 * - Milestone count
 * - Progress indicator
 * - Expandable details
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge, Button } from '../primitives';
import { ProgressBar } from './ProgressBar';

export interface YearGoal {
  id: string;
  title: string;
  category: string;
  completed: boolean;
}

export interface YearPlan {
  year: number;
  grade: number;
  theme: string;
  description: string;
  goals: YearGoal[];
  milestoneCount: number;
  completedMilestones: number;
  focus: string[];
}

export interface YearPlanCardProps {
  plan: YearPlan;
  isCurrentYear?: boolean;
  onViewDetails?: (year: number) => void;
  className?: string;
}

export const YearPlanCard: React.FC<YearPlanCardProps> = ({
  plan,
  isCurrentYear = false,
  onViewDetails,
  className = '',
}) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const completedGoals = plan.goals.filter((g) => g.completed).length;
  const totalGoals = plan.goals.length;
  const goalProgress = totalGoals > 0 ? (completedGoals / totalGoals) * 100 : 0;
  const milestoneProgress =
    plan.milestoneCount > 0 ? (plan.completedMilestones / plan.milestoneCount) * 100 : 0;

  return (
    <Card
      variant={isCurrentYear ? 'elevated' : 'default'}
      className={`${isCurrentYear ? 'ring-2 ring-ivy-green' : ''} ${className}`}
    >
      <CardHeader
        title={
          <div className="flex items-center gap-3">
            <span>{plan.year}</span>
            <Badge variant="ivy" size="sm">
              Grade {plan.grade}
            </Badge>
            {isCurrentYear && (
              <Badge variant="success" size="sm" dot>
                CURRENT
              </Badge>
            )}
          </div>
        }
        subtitle={plan.theme}
      />
      <CardBody>
        <div className="space-y-4">
          {/* Description */}
          <p className="text-sm text-gray-600">{plan.description}</p>

          {/* Progress */}
          <div className="space-y-3">
            <div>
              <div className="flex justify-between text-xs text-gray-600 mb-1">
                <span>Goals Progress</span>
                <span>
                  {completedGoals}/{totalGoals}
                </span>
              </div>
              <ProgressBar value={goalProgress} max={100} variant="ivy" size="sm" />
            </div>

            <div>
              <div className="flex justify-between text-xs text-gray-600 mb-1">
                <span>Milestones Progress</span>
                <span>
                  {plan.completedMilestones}/{plan.milestoneCount}
                </span>
              </div>
              <ProgressBar value={milestoneProgress} max={100} variant="success" size="sm" />
            </div>
          </div>

          {/* Focus areas */}
          <div>
            <h5 className="text-xs font-semibold text-gray-700 mb-2">Focus Areas</h5>
            <div className="flex flex-wrap gap-2">
              {plan.focus.map((area, index) => (
                <Badge key={index} variant="default" size="sm">
                  {area}
                </Badge>
              ))}
            </div>
          </div>

          {/* Goals preview */}
          <div>
            <button
              onClick={() => setIsExpanded(!isExpanded)}
              className="w-full text-left text-xs font-semibold text-gray-700 mb-2 flex items-center justify-between hover:text-ivy-green transition-colors"
            >
              <span>Goals ({totalGoals})</span>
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
              <div className="space-y-2 mt-2">
                {plan.goals.map((goal) => (
                  <div
                    key={goal.id}
                    className="flex items-start gap-2 text-sm p-2 bg-gray-50 rounded"
                  >
                    <div className="flex-shrink-0 mt-0.5">
                      {goal.completed ? (
                        <svg className="w-4 h-4 text-success" fill="currentColor" viewBox="0 0 20 20">
                          <path
                            fillRule="evenodd"
                            d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                            clipRule="evenodd"
                          />
                        </svg>
                      ) : (
                        <div className="w-4 h-4 border-2 border-gray-300 rounded-full" />
                      )}
                    </div>
                    <div className="flex-1">
                      <div className={goal.completed ? 'text-gray-500 line-through' : 'text-gray-900'}>
                        {goal.title}
                      </div>
                      <div className="text-xs text-gray-500 mt-0.5">{goal.category}</div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Action button */}
          {onViewDetails && (
            <div className="pt-2">
              <Button
                variant={isCurrentYear ? 'primary' : 'outline'}
                size="sm"
                fullWidth
                onClick={() => onViewDetails(plan.year)}
              >
                View Full Plan
              </Button>
            </div>
          )}
        </div>
      </CardBody>
    </Card>
  );
};

export default YearPlanCard;
