'use client';

/**
 * TaskBoard Component
 *
 * Kanban-style task board for managing tasks across workflow stages.
 * Part of Layer 2: Agent UI Components (Execution)
 *
 * Features:
 * - Multiple columns (To Do, In Progress, Blocked, Done)
 * - Drag-and-drop support
 * - Task priority indicators
 * - Due date tracking
 * - Category filtering
 * - Task count per column
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge, Button } from '../primitives';

export interface Task {
  id: string;
  title: string;
  description?: string;
  category: string;
  priority: 'high' | 'medium' | 'low';
  status: 'todo' | 'in-progress' | 'blocked' | 'done';
  dueDate?: string; // ISO date string
  tags?: string[];
  assignedTo?: string;
  estimatedHours?: number;
  completedAt?: string;
}

export interface TaskBoardProps {
  tasks?: Task[];
  onTaskClick?: (task: Task) => void;
  onTaskMove?: (taskId: string, newStatus: Task['status']) => void;
  onTaskCreate?: (status: Task['status']) => void;
  onTaskUpdate?: (taskId: string, updates: Partial<Task>) => void;
  onTaskDelete?: (taskId: string) => void;
  showCompletedTasks?: boolean;
  className?: string;
}

const COLUMNS: Array<{ id: Task['status']; label: string; color: string }> = [
  { id: 'todo', label: 'To Do', color: 'bg-gray-100' },
  { id: 'in-progress', label: 'In Progress', color: 'bg-blue-50' },
  { id: 'blocked', label: 'Blocked', color: 'bg-red-50' },
  { id: 'done', label: 'Done', color: 'bg-green-50' },
];

export const TaskBoard: React.FC<TaskBoardProps> = ({
  tasks = [],
  onTaskClick,
  onTaskMove,
  onTaskCreate,
  onTaskUpdate,
  onTaskDelete,
  showCompletedTasks = true,
  className = '',
}) => {
  const [draggedTask, setDraggedTask] = useState<string | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);

  // Get tasks for a specific column
  const getTasksForColumn = (status: Task['status']): Task[] => {
    let columnTasks = tasks.filter((task) => task.status === status);

    if (!showCompletedTasks && status === 'done') {
      return [];
    }

    if (selectedCategory) {
      columnTasks = columnTasks.filter((task) => task.category === selectedCategory);
    }

    return columnTasks.sort((a, b) => {
      // Sort by priority (high -> medium -> low)
      const priorityOrder = { high: 0, medium: 1, low: 2 };
      return priorityOrder[a.priority] - priorityOrder[b.priority];
    });
  };

  // Get unique categories
  const categories = Array.from(new Set(tasks.map((task) => task.category)));

  // Priority badge variant
  const getPriorityVariant = (priority: Task['priority']) => {
    switch (priority) {
      case 'high':
        return 'error';
      case 'medium':
        return 'warning';
      case 'low':
        return 'info';
    }
  };

  // Due date status
  const getDueDateStatus = (dueDate?: string) => {
    if (!dueDate) return null;

    const due = new Date(dueDate);
    const today = new Date();
    const diffDays = Math.ceil((due.getTime() - today.getTime()) / (1000 * 60 * 60 * 24));

    if (diffDays < 0) return { label: 'Overdue', variant: 'error' as const };
    if (diffDays === 0) return { label: 'Due Today', variant: 'warning' as const };
    if (diffDays <= 3) return { label: `${diffDays}d left`, variant: 'warning' as const };
    return { label: `${diffDays}d left`, variant: 'info' as const };
  };

  // Format date
  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  // Drag handlers
  const handleDragStart = (taskId: string) => {
    setDraggedTask(taskId);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (status: Task['status']) => {
    if (draggedTask) {
      onTaskMove?.(draggedTask, status);
      setDraggedTask(null);
    }
  };

  return (
    <div className={className}>
      {/* Filters */}
      <div className="mb-6 flex items-center gap-3">
        <span className="text-sm font-medium text-gray-700">Filter by category:</span>
        <Button
          variant={selectedCategory === null ? 'primary' : 'outline'}
          size="sm"
          onClick={() => setSelectedCategory(null)}
        >
          All
        </Button>
        {categories.map((category) => (
          <Button
            key={category}
            variant={selectedCategory === category ? 'primary' : 'outline'}
            size="sm"
            onClick={() => setSelectedCategory(category)}
          >
            {category}
          </Button>
        ))}
      </div>

      {/* Board */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {COLUMNS.map((column) => {
          const columnTasks = getTasksForColumn(column.id);

          return (
            <div
              key={column.id}
              className={`${column.color} rounded-lg p-4 min-h-[500px]`}
              onDragOver={handleDragOver}
              onDrop={() => handleDrop(column.id)}
            >
              {/* Column Header */}
              <div className="mb-4">
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-semibold text-gray-900">{column.label}</h3>
                  <Badge variant="default" size="sm">
                    {columnTasks.length}
                  </Badge>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  fullWidth
                  onClick={() => onTaskCreate?.(column.id)}
                  className="text-xs"
                >
                  + Add Task
                </Button>
              </div>

              {/* Tasks */}
              <div className="space-y-3">
                {columnTasks.map((task) => {
                  const dueDateStatus = getDueDateStatus(task.dueDate);

                  return (
                    <Card
                      key={task.id}
                      variant="elevated"
                      className="cursor-move hover:shadow-lg transition-shadow"
                      draggable
                      onDragStart={() => handleDragStart(task.id)}
                      onClick={() => onTaskClick?.(task)}
                    >
                      <CardBody className="p-3">
                        {/* Task Header */}
                        <div className="flex items-start justify-between gap-2 mb-2">
                          <h4 className="font-medium text-sm text-gray-900 flex-1">{task.title}</h4>
                          <Badge variant={getPriorityVariant(task.priority)} size="sm">
                            {task.priority}
                          </Badge>
                        </div>

                        {/* Task Description */}
                        {task.description && (
                          <p className="text-xs text-gray-600 mb-2 line-clamp-2">{task.description}</p>
                        )}

                        {/* Task Metadata */}
                        <div className="space-y-2">
                          {/* Category */}
                          <div className="flex items-center gap-2">
                            <svg className="w-3 h-3 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"
                              />
                            </svg>
                            <span className="text-xs text-gray-600">{task.category}</span>
                          </div>

                          {/* Due Date */}
                          {task.dueDate && dueDateStatus && (
                            <div className="flex items-center gap-2">
                              <svg className="w-3 h-3 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                  strokeWidth={2}
                                  d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"
                                />
                              </svg>
                              <span className="text-xs text-gray-600">{formatDate(task.dueDate)}</span>
                              <Badge variant={dueDateStatus.variant} size="sm">
                                {dueDateStatus.label}
                              </Badge>
                            </div>
                          )}

                          {/* Estimated Hours */}
                          {task.estimatedHours && (
                            <div className="flex items-center gap-2">
                              <svg className="w-3 h-3 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                  strokeWidth={2}
                                  d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"
                                />
                              </svg>
                              <span className="text-xs text-gray-600">{task.estimatedHours}h estimated</span>
                            </div>
                          )}

                          {/* Tags */}
                          {task.tags && task.tags.length > 0 && (
                            <div className="flex flex-wrap gap-1 mt-2">
                              {task.tags.map((tag) => (
                                <Badge key={tag} variant="default" size="sm">
                                  {tag}
                                </Badge>
                              ))}
                            </div>
                          )}
                        </div>
                      </CardBody>
                    </Card>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>

      {/* Summary Stats */}
      <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card variant="flat">
          <CardBody className="text-center">
            <div className="text-2xl font-bold text-gray-900">{tasks.length}</div>
            <div className="text-xs text-gray-600">Total Tasks</div>
          </CardBody>
        </Card>
        <Card variant="flat">
          <CardBody className="text-center">
            <div className="text-2xl font-bold text-blue-600">
              {tasks.filter((t) => t.status === 'in-progress').length}
            </div>
            <div className="text-xs text-gray-600">In Progress</div>
          </CardBody>
        </Card>
        <Card variant="flat">
          <CardBody className="text-center">
            <div className="text-2xl font-bold text-red-600">
              {tasks.filter((t) => t.status === 'blocked').length}
            </div>
            <div className="text-xs text-gray-600">Blocked</div>
          </CardBody>
        </Card>
        <Card variant="flat">
          <CardBody className="text-center">
            <div className="text-2xl font-bold text-green-600">
              {tasks.filter((t) => t.status === 'done').length}
            </div>
            <div className="text-xs text-gray-600">Completed</div>
          </CardBody>
        </Card>
      </div>
    </div>
  );
};

export default TaskBoard;
