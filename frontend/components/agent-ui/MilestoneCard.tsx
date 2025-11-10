'use client';

/**
 * MilestoneCard Component
 *
 * Card for displaying individual milestones in the roadmap.
 * Part of Layer 2: Agent UI Components (GamePlan)
 *
 * Features:
 * - Deadline display
 * - Progress indicator
 * - Status badge
 * - Task checklist
 * - Priority indicator
 */

import React from 'react';
import { Card, CardHeader, CardBody, Badge, Button } from '../primitives';
import { ProgressBar } from './ProgressBar';

export interface MilestoneTask {
  id: string;
  title: string;
  completed: boolean;
}

export interface Milestone {
  id: string;
  title: string;
  description: string;
  deadline: string;
  status: 'not-started' | 'in-progress' | 'completed' | 'overdue';
  priority: 'high' | 'medium' | 'low';
  category: string;
  tasks: MilestoneTask[];
  progress: number; // 0-100
}

export interface MilestoneCardProps {
  milestone: Milestone;
  onTaskToggle?: (milestoneId: string, taskId: string) => void;
  onEdit?: (milestoneId: string) => void;
  className?: string;
}

export const MilestoneCard: React.FC<MilestoneCardProps> = ({
  milestone,
  onTaskToggle,
  onEdit,
  className = '',
}) => {
  const completedTasks = milestone.tasks.filter((t) => t.completed).length;
  const totalTasks = milestone.tasks.length;
  const progressPercentage = totalTasks > 0 ? (completedTasks / totalTasks) * 100 : 0;

  /**
   * Get status badge variant
   */
  const getStatusVariant = () => {
    switch (milestone.status) {
      case 'completed':
        return 'success' as const;
      case 'in-progress':
        return 'ivy' as const;
      case 'overdue':
        return 'error' as const;
      default:
        return 'default' as const;
    }
  };

  /**
   * Get priority badge variant
   */
  const getPriorityVariant = () => {
    switch (milestone.priority) {
      case 'high':
        return 'error' as const;
      case 'medium':
        return 'warning' as const;
      default:
        return 'info' as const;
    }
  };

  /**
   * Format deadline
   */
  const formatDeadline = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const daysUntil = Math.ceil((date.getTime() - now.getTime()) / (1000 * 60 * 60 * 24));

    const formattedDate = date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });

    if (daysUntil < 0) {
      return { text: formattedDate, label: `${Math.abs(daysUntil)} days overdue`, isOverdue: true };
    } else if (daysUntil === 0) {
      return { text: formattedDate, label: 'Due today', isOverdue: false };
    } else if (daysUntil <= 7) {
      return { text: formattedDate, label: `${daysUntil} days left`, isOverdue: false };
    } else {
      return { text: formattedDate, label: '', isOverdue: false };
    }
  };

  const deadline = formatDeadline(milestone.deadline);

  return (
    <Card variant="default" className={className}>
      <CardHeader
        title={milestone.title}
        subtitle={milestone.description}
        action={
          <div className="flex items-center gap-2">
            <Badge variant={getPriorityVariant()} size="sm">
              {milestone.priority.toUpperCase()}
            </Badge>
            <Badge variant={getStatusVariant()} size="sm">
              {milestone.status.replace('-', ' ').toUpperCase()}
            </Badge>
          </div>
        }
      />
      <CardBody>
        <div className="space-y-4">
          {/* Deadline */}
          <div className="flex items-center justify-between text-sm">
            <div>
              <span className="text-gray-500">Deadline:</span>
              <span className="ml-2 font-medium text-gray-900">
                {deadline.text}
              </span>
            </div>
            {deadline.label && (
              <Badge
                variant={deadline.isOverdue ? 'error' : 'warning'}
                size="sm"
                dot
              >
                {deadline.label}
              </Badge>
            )}
          </div>

          {/* Category */}
          <div className="text-sm">
            <span className="text-gray-500">Category:</span>
            <span className="ml-2 text-gray-700">{milestone.category}</span>
          </div>

          {/* Progress */}
          <div>
            <ProgressBar
              value={progressPercentage}
              max={100}
              variant={milestone.status === 'completed' ? 'success' : 'ivy'}
              size="md"
              showLabel
              label={`Progress (${completedTasks}/${totalTasks} tasks)`}
            />
          </div>

          {/* Task checklist */}
          {milestone.tasks.length > 0 && (
            <div>
              <h5 className="text-sm font-semibold text-gray-900 mb-2">Tasks</h5>
              <div className="space-y-2">
                {milestone.tasks.slice(0, 3).map((task) => (
                  <label
                    key={task.id}
                    className="flex items-center gap-2 text-sm cursor-pointer hover:bg-gray-50 p-1 rounded transition-colors"
                  >
                    <input
                      type="checkbox"
                      checked={task.completed}
                      onChange={() => onTaskToggle?.(milestone.id, task.id)}
                      className="w-4 h-4 text-ivy-green border-gray-300 rounded focus:ring-ivy-green"
                    />
                    <span className={task.completed ? 'text-gray-400 line-through' : 'text-gray-700'}>
                      {task.title}
                    </span>
                  </label>
                ))}
                {milestone.tasks.length > 3 && (
                  <p className="text-xs text-gray-500 ml-6">
                    +{milestone.tasks.length - 3} more tasks
                  </p>
                )}
              </div>
            </div>
          )}

          {/* Actions */}
          {onEdit && (
            <div className="pt-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() => onEdit(milestone.id)}
                fullWidth
              >
                Edit Milestone
              </Button>
            </div>
          )}
        </div>
      </CardBody>
    </Card>
  );
};

export default MilestoneCard;
