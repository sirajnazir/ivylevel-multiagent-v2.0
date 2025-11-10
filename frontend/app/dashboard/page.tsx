/**
 * Dashboard Page
 *
 * Student dashboard with:
 * - Goal progress overview
 * - Agent status cards
 * - Quick actions
 * - Recent activity
 *
 * File: frontend/app/dashboard/page.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React from 'react';
import { ProtectedRoute, useAuth } from '@/lib/auth/AuthContext';
import { useGoalProgress, useOrchestration } from '@/lib/orchestration/useOrchestration';
import { AgentCard } from '@/components/core/AgentAvatar';
import type { AgentId } from '@/components/core/AgentAvatar';
import Link from 'next/link';

function DashboardContent() {
  const { user } = useAuth();
  const { goals, isLoading: goalsLoading, refresh } = useGoalProgress();
  const { orchestrationStatus } = useOrchestration();

  const agents: Array<{ id: AgentId; description: string }> = [
    { id: 'assessment', description: 'Analyze your profile and identify opportunities for improvement' },
    { id: 'gameplan', description: 'Create your strategic roadmap to college success' },
    { id: 'execution', description: 'Manage your weekly 168-hour schedule and track progress' },
    { id: 'awards', description: 'Find and apply to prestigious awards and competitions' },
    { id: 'extracurriculars', description: 'Build impactful extracurricular activities' },
    { id: 'programs', description: 'Discover summer programs and research opportunities' },
    { id: 'scholarships', description: 'Search for scholarships and financial aid' },
  ];

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="md:flex md:items-center md:justify-between">
            <div className="flex-1 min-w-0">
              <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                Welcome back, {user?.first_name || 'Student'}!
              </h1>
              <p className="mt-1 text-sm text-gray-600 dark:text-gray-400">
                Your personalized college admissions dashboard
              </p>
            </div>
            <div className="mt-4 flex md:mt-0 md:ml-4">
              <Link
                href="/orchestration"
                className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                Start Coaching Session
              </Link>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Progress Overview */}
        {goals && !goalsLoading && (
          <div className="mb-8">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
              Your Progress
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
                <div className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-1">
                  Overall Progress
                </div>
                <div className="text-3xl font-bold text-blue-600 dark:text-blue-400">
                  {goals.completion_percentage.toFixed(0)}%
                </div>
                <div className="mt-2 w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                  <div
                    className="bg-blue-600 h-2 rounded-full transition-all"
                    style={{ width: `${goals.completion_percentage}%` }}
                  />
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
                <div className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-1">
                  Current Phase
                </div>
                <div className="text-2xl font-bold text-purple-600 dark:text-purple-400 capitalize">
                  {goals.current_phase}
                </div>
                <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  Coaching phase
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
                <div className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-1">
                  Weeks Completed
                </div>
                <div className="text-3xl font-bold text-green-600 dark:text-green-400">
                  {goals.progress.weeks_completed || 0}
                </div>
                <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  of 93 weeks
                </div>
              </div>

              <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
                <div className="text-sm font-medium text-gray-600 dark:text-gray-400 mb-1">
                  Actions Completed
                </div>
                <div className="text-3xl font-bold text-orange-600 dark:text-orange-400">
                  {goals.progress.actions_completed || 0}
                </div>
                <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  Total completed
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Milestones */}
        {goals && !goalsLoading && (
          <div className="mb-8">
            <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
              Milestones
            </h2>
            <div className="bg-white dark:bg-gray-800 rounded-lg p-6 border border-gray-200 dark:border-gray-700">
              <div className="space-y-4">
                {Object.entries(goals.milestones).map(([milestone, completed]) => (
                  <div key={milestone} className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div
                        className={`
                          w-6 h-6 rounded-full flex items-center justify-center
                          ${completed
                            ? 'bg-green-500 text-white'
                            : 'bg-gray-200 dark:bg-gray-700 text-gray-400'
                          }
                        `}
                      >
                        {completed && (
                          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                            <path
                              fillRule="evenodd"
                              d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                              clipRule="evenodd"
                            />
                          </svg>
                        )}
                      </div>
                      <span className="text-gray-900 dark:text-white capitalize">
                        {milestone.replace(/_/g, ' ')}
                      </span>
                    </div>
                    <span
                      className={`text-sm ${
                        completed
                          ? 'text-green-600 dark:text-green-400'
                          : 'text-gray-500 dark:text-gray-400'
                      }`}
                    >
                      {completed ? 'Complete' : 'Pending'}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Agent Team */}
        <div>
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Your Coaching Team
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {agents.map((agent) => {
              const agentStatus = orchestrationStatus?.agents.find((a) => a.id === agent.id);

              return (
                <Link key={agent.id} href="/orchestration">
                  <AgentCard
                    agentId={agent.id}
                    status={agentStatus?.status || 'idle'}
                    progress={agentStatus?.progress}
                    description={agent.description}
                    active={orchestrationStatus?.current_agent === agent.id}
                  />
                </Link>
              );
            })}
          </div>
        </div>

        {/* Quick Actions */}
        <div className="mt-8">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Quick Actions
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Link
              href="/orchestration"
              className="block p-6 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg hover:border-blue-500 dark:hover:border-blue-400 transition-colors"
            >
              <div className="text-4xl mb-2">💬</div>
              <h3 className="font-semibold text-gray-900 dark:text-white mb-1">
                Chat with Agents
              </h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Start a coaching session with our AI agents
              </p>
            </Link>

            <Link
              href="/specialists"
              className="block p-6 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg hover:border-purple-500 dark:hover:border-purple-400 transition-colors"
            >
              <div className="text-4xl mb-2">🎯</div>
              <h3 className="font-semibold text-gray-900 dark:text-white mb-1">
                Get Recommendations
              </h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Explore awards, programs, and scholarships
              </p>
            </Link>

            <button
              onClick={refresh}
              className="block p-6 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg hover:border-green-500 dark:hover:border-green-400 transition-colors text-left w-full"
            >
              <div className="text-4xl mb-2">🔄</div>
              <h3 className="font-semibold text-gray-900 dark:text-white mb-1">
                Refresh Progress
              </h3>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Update your latest achievements and milestones
              </p>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  return (
    <ProtectedRoute requiredRoles={['student', 'coach']}>
      <DashboardContent />
    </ProtectedRoute>
  );
}
