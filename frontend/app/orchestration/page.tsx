/**
 * Orchestration Page
 *
 * Full-screen multi-agent chat interface:
 * - Uses MultiAgentChat component
 * - Shows agent status grid
 * - Displays goal progress
 * - Protected route (student only)
 *
 * File: frontend/app/orchestration/page.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React, { useState } from 'react';
import { ProtectedRoute } from '@/lib/auth/AuthContext';
import { useOrchestration, useGoalProgress } from '@/lib/orchestration/useOrchestration';
import { MultiAgentChat } from '@/components/multi-agent/MultiAgentChat';
import { AgentId, AgentCard, getAgentConfig } from '@/components/core/AgentAvatar';

// ===== Agent Status Grid =====

function AgentStatusGrid() {
  const { orchestrationStatus } = useOrchestration();

  if (!orchestrationStatus) {
    return (
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        {[...Array(7)].map((_, i) => (
          <div key={i} className="h-32 bg-gray-100 dark:bg-gray-800 rounded-lg animate-pulse" />
        ))}
      </div>
    );
  }

  const agents = orchestrationStatus.agents || [];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      {agents.map((agent) => {
        const config = getAgentConfig(agent.id);

        return (
          <AgentCard
            key={agent.id}
            agentId={agent.id}
            status={agent.status}
            progress={agent.progress}
            description={getAgentDescription(agent.id)}
            active={orchestrationStatus.current_agent === agent.id}
          />
        );
      })}
    </div>
  );
}

// ===== Goal Progress Banner =====

function GoalProgressBanner() {
  const { goals, isLoading } = useGoalProgress();

  if (isLoading || !goals) {
    return (
      <div className="bg-white dark:bg-gray-800 rounded-lg p-4 mb-6 shadow-sm">
        <div className="h-20 bg-gray-100 dark:bg-gray-700 rounded animate-pulse" />
      </div>
    );
  }

  const milestones = goals.milestones || {};
  const progress = goals.progress || {};
  const completedMilestones = Object.values(milestones).filter(Boolean).length;
  const totalMilestones = Object.keys(milestones).length;

  return (
    <div className="bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-900/20 dark:to-purple-900/20 rounded-lg p-6 mb-6 shadow-sm border border-blue-100 dark:border-blue-800">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-lg font-bold text-gray-900 dark:text-white">
            Your Journey Progress
          </h3>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            Phase: {goals.current_phase || 'initial'}
          </p>
        </div>
        <div className="text-right">
          <div className="text-3xl font-bold text-blue-600 dark:text-blue-400">
            {goals.completion_percentage?.toFixed(0) || 0}%
          </div>
          <div className="text-xs text-gray-600 dark:text-gray-400">
            Complete
          </div>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        <div className="text-center">
          <div className="text-2xl font-bold text-gray-900 dark:text-white">
            {completedMilestones}/{totalMilestones}
          </div>
          <div className="text-xs text-gray-600 dark:text-gray-400">
            Milestones
          </div>
        </div>

        <div className="text-center">
          <div className="text-2xl font-bold text-gray-900 dark:text-white">
            {progress.weeks_completed || 0}
          </div>
          <div className="text-xs text-gray-600 dark:text-gray-400">
            Weeks
          </div>
        </div>

        <div className="text-center">
          <div className="text-2xl font-bold text-gray-900 dark:text-white">
            {progress.actions_completed || 0}
          </div>
          <div className="text-xs text-gray-600 dark:text-gray-400">
            Actions
          </div>
        </div>

        <div className="text-center">
          <div className="text-2xl font-bold text-gray-900 dark:text-white">
            {progress.awards_applied || 0}
          </div>
          <div className="text-xs text-gray-600 dark:text-gray-400">
            Awards
          </div>
        </div>

        <div className="text-center">
          <div className="text-2xl font-bold text-gray-900 dark:text-white">
            {progress.essays_written || 0}
          </div>
          <div className="text-xs text-gray-600 dark:text-gray-400">
            Essays
          </div>
        </div>
      </div>
    </div>
  );
}

// ===== Helper Functions =====

function getAgentDescription(agentId: AgentId): string {
  const descriptions: Record<AgentId, string> = {
    assessment: 'Analyze your profile and calculate your IvyScore',
    gameplan: 'Create your strategic 93-week roadmap',
    execution: 'Execute week-by-week action plans',
    awards: 'Find and apply to relevant awards',
    extracurriculars: 'Optimize your EC portfolio',
    programs: 'Discover summer programs',
    scholarships: 'Identify scholarship opportunities',
  };

  return descriptions[agentId] || '';
}

// ===== Main Component =====

function OrchestrationContent() {
  const [showAgentGrid, setShowAgentGrid] = useState(true);

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      {/* Header */}
      <div className="bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 sticky top-0 z-10 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
                Multi-Agent Coaching
              </h1>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                Your AI coaching team is ready to help you achieve your goals
              </p>
            </div>

            <button
              onClick={() => setShowAgentGrid(!showAgentGrid)}
              className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-gray-100 dark:bg-gray-800 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
            >
              {showAgentGrid ? 'Hide' : 'Show'} Agent Status
            </button>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 py-6">
        {/* Goal Progress */}
        {showAgentGrid && <GoalProgressBanner />}

        {/* Agent Status Grid */}
        {showAgentGrid && <AgentStatusGrid />}

        {/* Chat Interface */}
        <div className="bg-white dark:bg-gray-900 rounded-xl shadow-lg" style={{ height: 'calc(100vh - 400px)', minHeight: '500px' }}>
          <MultiAgentChat
            showIntelligence={true}
            onAgentSwitch={(agentId) => {
              console.log('Switched to agent:', agentId);
            }}
          />
        </div>
      </div>

      {/* Help Section */}
      <div className="max-w-7xl mx-auto px-4 py-6">
        <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-6 border border-blue-100 dark:border-blue-800">
          <h3 className="text-lg font-semibold text-blue-900 dark:text-blue-100 mb-2">
            💡 How to use Multi-Agent Coaching
          </h3>
          <ul className="space-y-2 text-sm text-blue-800 dark:text-blue-200">
            <li className="flex items-start gap-2">
              <span className="font-bold">1.</span>
              <span>Start with the <strong>Assessment Agent</strong> to analyze your profile and get your IvyScore</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="font-bold">2.</span>
              <span>Move to the <strong>GamePlan Agent</strong> to create your strategic 93-week roadmap</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="font-bold">3.</span>
              <span>Work with the <strong>Execution Agent</strong> for week-by-week guidance</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="font-bold">4.</span>
              <span>Consult <strong>Specialist Agents</strong> (Awards, ECs, Programs, Scholarships) as needed</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="font-bold">5.</span>
              <span>Agents will automatically suggest <strong>handoffs</strong> when you're ready for the next phase</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  );
}

// ===== Exported Page =====

export default function OrchestrationPage() {
  return (
    <ProtectedRoute requiredRoles={['student']}>
      <OrchestrationContent />
    </ProtectedRoute>
  );
}
