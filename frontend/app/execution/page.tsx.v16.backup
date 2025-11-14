'use client';

/**
 * Execution Agent Page
 *
 * 168-hour weekly execution and task management interface.
 * Demonstrates Phase 4 components in action.
 *
 * Features:
 * - 168-hour weekly scheduler
 * - Kanban task board
 * - Weekly check-ins
 * - Progress tracking
 * - Time blocking tools
 */

import { useState } from 'react';
import { useStudent } from '@/lib/context';
import {
  Card,
  CardHeader,
  CardBody,
  Badge,
  Button,
  Skeleton,
} from '@/components/primitives';
import {
  WeekScheduler,
  TaskBoard,
  CheckInForm,
  ProgressTracker,
  TimeBlocker,
  TimeBlock,
  Task,
  CheckInData,
  ProgressMetric,
  StreakData,
  WeeklyProgress,
  TimeBlockTemplate,
} from '@/components/agent-ui';

export default function ExecutionPage() {
  const { student, loading } = useStudent();
  const [activeTab, setActiveTab] = useState<'schedule' | 'tasks' | 'checkin' | 'progress' | 'timeblock'>('schedule');
  const [showCheckInForm, setShowCheckInForm] = useState(false);

  // Sample time blocks
  const sampleTimeBlocks: TimeBlock[] = [
    {
      id: '1',
      title: 'AP Calculus Study',
      category: 'Academic',
      startTime: '09:00',
      endTime: '10:30',
      dayOfWeek: 0,
      color: '#4F46E5',
      priority: 'high',
    },
    {
      id: '2',
      title: 'SAT Math Practice',
      category: 'Test Prep',
      startTime: '14:00',
      endTime: '15:30',
      dayOfWeek: 0,
      color: '#059669',
      priority: 'high',
    },
    {
      id: '3',
      title: 'Coding Club Meeting',
      category: 'Extracurricular',
      startTime: '15:45',
      endTime: '17:00',
      dayOfWeek: 1,
      color: '#8B5CF6',
      priority: 'medium',
    },
    {
      id: '4',
      title: 'Research Project',
      category: 'Passion Project',
      startTime: '10:00',
      endTime: '12:00',
      dayOfWeek: 2,
      color: '#EC4899',
      priority: 'high',
    },
    {
      id: '5',
      title: 'Essay Writing',
      category: 'Academic',
      startTime: '19:00',
      endTime: '20:30',
      dayOfWeek: 3,
      color: '#4F46E5',
      priority: 'medium',
    },
  ];

  // Sample tasks
  const sampleTasks: Task[] = [
    {
      id: 't1',
      title: 'Complete Calculus Problem Set',
      description: 'Chapter 5 exercises 1-30',
      category: 'Academic',
      priority: 'high',
      status: 'in-progress',
      dueDate: '2025-11-10',
      estimatedHours: 2,
    },
    {
      id: 't2',
      title: 'SAT Practice Test',
      description: 'Full-length practice test with review',
      category: 'Test Prep',
      priority: 'high',
      status: 'todo',
      dueDate: '2025-11-12',
      estimatedHours: 4,
      tags: ['SAT', 'Practice Test'],
    },
    {
      id: 't3',
      title: 'Draft College Essay',
      description: 'Common App personal statement first draft',
      category: 'Applications',
      priority: 'high',
      status: 'in-progress',
      dueDate: '2025-11-15',
      estimatedHours: 3,
    },
    {
      id: 't4',
      title: 'Science Fair Research',
      description: 'Gather data for hypothesis testing',
      category: 'Awards',
      priority: 'medium',
      status: 'todo',
      dueDate: '2025-11-20',
      estimatedHours: 5,
    },
    {
      id: 't5',
      title: 'Club Newsletter',
      description: 'Write and send monthly newsletter',
      category: 'Leadership',
      priority: 'medium',
      status: 'blocked',
      dueDate: '2025-11-11',
      estimatedHours: 1,
    },
    {
      id: 't6',
      title: 'AP Physics Assignment',
      description: 'Lab report submission',
      category: 'Academic',
      priority: 'low',
      status: 'done',
      dueDate: '2025-11-08',
      estimatedHours: 2,
      completedAt: '2025-11-07',
    },
  ];

  // Sample progress metrics
  const sampleMetrics: ProgressMetric[] = [
    {
      id: 'm1',
      label: 'Study Hours',
      current: 38,
      target: 45,
      unit: 'hours',
      trend: 'up',
      trendValue: 12,
    },
    {
      id: 'm2',
      label: 'Tasks Completed',
      current: 12,
      target: 15,
      unit: 'tasks',
      trend: 'up',
      trendValue: 5,
    },
    {
      id: 'm3',
      label: 'SAT Practice Tests',
      current: 3,
      target: 5,
      unit: 'tests',
      trend: 'stable',
      trendValue: 0,
    },
  ];

  // Sample streak data
  const sampleStreak: StreakData = {
    current: 14,
    longest: 21,
    lastUpdated: new Date().toISOString(),
  };

  // Sample weekly progress
  const sampleWeeklyData: WeeklyProgress[] = [
    {
      week: '2025-10-28',
      goalsCompleted: 8,
      goalsPlanned: 10,
      hoursWorked: 42,
      mood: 4,
    },
    {
      week: '2025-11-04',
      goalsCompleted: 12,
      goalsPlanned: 15,
      hoursWorked: 38,
      mood: 3,
    },
    {
      week: '2025-11-11',
      goalsCompleted: 10,
      goalsPlanned: 12,
      hoursWorked: 45,
      mood: 5,
    },
  ];

  // Calculate total scheduled hours
  const totalScheduledHours = sampleTimeBlocks.reduce((sum, block) => {
    const start = parseFloat(block.startTime.split(':')[0]) + parseFloat(block.startTime.split(':')[1]) / 60;
    const end = parseFloat(block.endTime.split(':')[0]) + parseFloat(block.endTime.split(':')[1]) / 60;
    return sum + (end - start);
  }, 0);

  const handleCheckInSubmit = (data: CheckInData) => {
    console.log('Check-in submitted:', data);
    setShowCheckInForm(false);
    // TODO: Send to backend API
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <Skeleton height="3rem" className="mb-6" />
        <div className="grid grid-cols-1 gap-6">
          <Skeleton height="500px" />
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Page Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <h1 className="text-3xl font-bold text-gray-900">Execution Agent</h1>
          <Badge agentType="execution" size="lg">
            EX
          </Badge>
        </div>
        <p className="text-gray-600">
          Manage your 168-hour weekly schedule and execute your strategic plan
        </p>
      </div>

      {/* Quick Actions */}
      <div className="mb-6 flex gap-3">
        <Button
          variant={showCheckInForm ? 'secondary' : 'primary'}
          onClick={() => setShowCheckInForm(!showCheckInForm)}
        >
          {showCheckInForm ? 'Cancel Check-In' : '✓ Weekly Check-In'}
        </Button>
        <Button variant="outline">+ Add Task</Button>
        <Button variant="outline">+ Time Block</Button>
      </div>

      {/* Check-In Form (if active) */}
      {showCheckInForm && (
        <div className="mb-6">
          <CheckInForm
            onSubmit={handleCheckInSubmit}
            onCancel={() => setShowCheckInForm(false)}
            weekOf={new Date().toISOString().split('T')[0]}
          />
        </div>
      )}

      {/* Tabs */}
      <div className="mb-6 border-b border-border-light">
        <div className="flex gap-6">
          {[
            { id: 'schedule', label: '168-Hour Schedule' },
            { id: 'tasks', label: 'Task Board' },
            { id: 'timeblock', label: 'Time Blocking' },
            { id: 'progress', label: 'Progress Tracker' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`
                pb-3 px-1 text-sm font-medium border-b-2 transition-colors
                ${
                  activeTab === tab.id
                    ? 'border-ivy-green text-ivy-green'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }
              `}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      {activeTab === 'schedule' && (
        <div>
          <WeekScheduler
            blocks={sampleTimeBlocks}
            onBlockClick={(block) => console.log('Block clicked:', block)}
            onBlockAdd={(day, time) => console.log('Add block:', day, time)}
          />
        </div>
      )}

      {activeTab === 'tasks' && (
        <div>
          <TaskBoard
            tasks={sampleTasks}
            onTaskClick={(task) => console.log('Task clicked:', task)}
            onTaskMove={(taskId, status) => console.log('Move task:', taskId, status)}
            onTaskCreate={(status) => console.log('Create task in:', status)}
          />
        </div>
      )}

      {activeTab === 'timeblock' && (
        <div>
          <TimeBlocker
            totalHoursScheduled={totalScheduledHours}
            onCreateBlock={(template, startTime, day) =>
              console.log('Create block:', template, startTime, day)
            }
            onCreateCustomBlock={(block) => console.log('Custom block:', block)}
          />
        </div>
      )}

      {activeTab === 'progress' && (
        <div>
          <ProgressTracker
            metrics={sampleMetrics}
            streak={sampleStreak}
            weeklyData={sampleWeeklyData}
            totalGoals={35}
            completedGoals={22}
            totalMilestones={12}
            completedMilestones={7}
          />
        </div>
      )}
    </div>
  );
}
