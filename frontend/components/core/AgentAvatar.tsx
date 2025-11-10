/**
 * Agent Avatar Component
 *
 * Displays agent avatars with:
 * - 7 agent types with unique icons and colors
 * - 4 size variants (sm, md, lg, xl)
 * - 4 status types (idle, active, thinking, complete)
 * - Group display and card layout variants
 *
 * File: frontend/components/core/AgentAvatar.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React from 'react';

// ===== Types =====

export type AgentId =
  | 'assessment'
  | 'gameplan'
  | 'execution'
  | 'awards'
  | 'extracurriculars'
  | 'programs'
  | 'scholarships';

export type AgentStatus = 'idle' | 'active' | 'thinking' | 'complete';
export type AgentSize = 'sm' | 'md' | 'lg' | 'xl';

export interface AgentConfig {
  id: AgentId;
  name: string;
  icon: string;
  color: string;
  description: string;
}

export interface AgentAvatarProps {
  agentId: AgentId;
  size?: AgentSize;
  status?: AgentStatus;
  showName?: boolean;
  showStatus?: boolean;
  className?: string;
  onClick?: () => void;
}

export interface AgentCardProps extends AgentAvatarProps {
  description?: string;
  progress?: number;
  active?: boolean;
}

// ===== Configuration =====

const AGENT_CONFIGS: Record<AgentId, AgentConfig> = {
  assessment: {
    id: 'assessment',
    name: 'Assessment Agent',
    icon: '🎯',
    color: '#3b82f6', // blue-500
    description: 'Analyzes your profile and calculates your IvyScore',
  },
  gameplan: {
    id: 'gameplan',
    name: 'GamePlan Agent',
    icon: '📋',
    color: '#8b5cf6', // violet-500
    description: 'Creates your strategic 93-week roadmap',
  },
  execution: {
    id: 'execution',
    name: 'Execution Agent',
    icon: '⚡',
    color: '#f59e0b', // amber-500
    description: 'Manages your weekly action plans',
  },
  awards: {
    id: 'awards',
    name: 'Awards Specialist',
    icon: '🏆',
    color: '#eab308', // yellow-500
    description: 'Finds relevant awards and competitions',
  },
  extracurriculars: {
    id: 'extracurriculars',
    name: 'ECs Specialist',
    icon: '🎭',
    color: '#ec4899', // pink-500
    description: 'Optimizes your extracurricular activities',
  },
  programs: {
    id: 'programs',
    name: 'Programs Specialist',
    icon: '🎓',
    color: '#14b8a6', // teal-500
    description: 'Discovers summer programs and research opportunities',
  },
  scholarships: {
    id: 'scholarships',
    name: 'Scholarships Specialist',
    icon: '💰',
    color: '#22c55e', // green-500
    description: 'Identifies scholarship opportunities',
  },
};

const SIZE_CONFIG = {
  sm: { avatar: 'w-8 h-8', text: 'text-base', name: 'text-xs' },
  md: { avatar: 'w-12 h-12', text: 'text-xl', name: 'text-sm' },
  lg: { avatar: 'w-16 h-16', text: 'text-3xl', name: 'text-base' },
  xl: { avatar: 'w-24 h-24', text: 'text-5xl', name: 'text-lg' },
};

// ===== Utility Functions =====

export function getAgentConfig(agentId: AgentId): AgentConfig {
  return AGENT_CONFIGS[agentId];
}

function getStatusColor(status: AgentStatus): string {
  switch (status) {
    case 'active':
      return 'bg-green-500';
    case 'thinking':
      return 'bg-yellow-500 animate-pulse';
    case 'complete':
      return 'bg-blue-500';
    case 'idle':
    default:
      return 'bg-gray-400';
  }
}

function getStatusLabel(status: AgentStatus): string {
  switch (status) {
    case 'active':
      return 'Active';
    case 'thinking':
      return 'Thinking...';
    case 'complete':
      return 'Complete';
    case 'idle':
    default:
      return 'Idle';
  }
}

// ===== Main Component =====

export function AgentAvatar({
  agentId,
  size = 'md',
  status = 'idle',
  showName = false,
  showStatus = false,
  className = '',
  onClick,
}: AgentAvatarProps) {
  const config = getAgentConfig(agentId);
  const sizeConfig = SIZE_CONFIG[size];

  return (
    <div
      className={`inline-flex flex-col items-center gap-2 ${className}`}
      onClick={onClick}
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
    >
      {/* Avatar Circle */}
      <div className="relative">
        <div
          className={`
            ${sizeConfig.avatar}
            rounded-full flex items-center justify-center
            transition-all duration-300
            ${onClick ? 'cursor-pointer hover:scale-110' : ''}
          `}
          style={{ backgroundColor: config.color }}
        >
          <span className={`${sizeConfig.text}`}>{config.icon}</span>
        </div>

        {/* Status Indicator */}
        {showStatus && (
          <div
            className={`
              absolute -bottom-1 -right-1
              w-3 h-3 rounded-full border-2 border-white
              ${getStatusColor(status)}
            `}
            title={getStatusLabel(status)}
          />
        )}
      </div>

      {/* Agent Name */}
      {showName && (
        <div className="text-center">
          <div className={`font-medium text-gray-900 dark:text-white ${sizeConfig.name}`}>
            {config.name}
          </div>
          {showStatus && (
            <div className="text-xs text-gray-600 dark:text-gray-400">
              {getStatusLabel(status)}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ===== Agent Card Component =====

export function AgentCard({
  agentId,
  size = 'md',
  status = 'idle',
  description,
  progress,
  active = false,
  className = '',
  onClick,
}: AgentCardProps) {
  const config = getAgentConfig(agentId);

  return (
    <div
      className={`
        bg-white dark:bg-gray-800 rounded-lg p-4 border-2 transition-all
        ${active ? 'border-blue-500 shadow-lg' : 'border-gray-200 dark:border-gray-700'}
        ${onClick ? 'cursor-pointer hover:shadow-md hover:scale-[1.02]' : ''}
        ${className}
      `}
      onClick={onClick}
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
    >
      <div className="flex items-start gap-3">
        {/* Avatar */}
        <AgentAvatar agentId={agentId} size={size} status={status} showStatus />

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between mb-1">
            <h3 className="font-semibold text-gray-900 dark:text-white">
              {config.name}
            </h3>
            {active && (
              <span className="px-2 py-0.5 bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 text-xs font-medium rounded">
                Active
              </span>
            )}
          </div>

          <p className="text-sm text-gray-600 dark:text-gray-400 mb-3">
            {description || config.description}
          </p>

          {/* Progress Bar */}
          {progress !== undefined && (
            <div className="space-y-1">
              <div className="flex items-center justify-between text-xs text-gray-600 dark:text-gray-400">
                <span>Progress</span>
                <span>{progress}%</span>
              </div>
              <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                <div
                  className="h-2 rounded-full transition-all"
                  style={{
                    width: `${progress}%`,
                    backgroundColor: config.color,
                  }}
                />
              </div>
            </div>
          )}

          {/* Status Badge */}
          <div className="mt-2 flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${getStatusColor(status)}`} />
            <span className="text-xs text-gray-600 dark:text-gray-400">
              {getStatusLabel(status)}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

// ===== Agent Avatar Group =====

interface AgentAvatarGroupProps {
  agentIds: AgentId[];
  size?: AgentSize;
  max?: number;
  className?: string;
}

export function AgentAvatarGroup({
  agentIds,
  size = 'md',
  max = 5,
  className = '',
}: AgentAvatarGroupProps) {
  const displayAgents = agentIds.slice(0, max);
  const remaining = agentIds.length - max;

  return (
    <div className={`flex items-center ${className}`}>
      {displayAgents.map((agentId, index) => (
        <div
          key={agentId}
          className="-ml-2 first:ml-0"
          style={{ zIndex: displayAgents.length - index }}
        >
          <AgentAvatar agentId={agentId} size={size} />
        </div>
      ))}

      {remaining > 0 && (
        <div
          className={`
            -ml-2 rounded-full bg-gray-200 dark:bg-gray-700
            flex items-center justify-center
            ${SIZE_CONFIG[size].avatar}
          `}
        >
          <span className={`text-gray-600 dark:text-gray-400 font-medium ${SIZE_CONFIG[size].name}`}>
            +{remaining}
          </span>
        </div>
      )}
    </div>
  );
}
