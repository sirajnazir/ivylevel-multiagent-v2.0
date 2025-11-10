/**
 * IvyScore Card Component
 *
 * Displays student's IvyScore with:
 * - Large circular progress indicator
 * - Score breakdown by category
 * - Agent contributions display
 * - Gap indicators
 * - Clickable areas for drill-down
 *
 * File: frontend/components/visualizations/IvyScoreCard.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React, { useState } from 'react';

// ===== Types =====

export interface ScoreBreakdown {
  academic: number;
  extracurricular: number;
  leadership: number;
  service: number;
  passion: number;
}

export interface AgentContribution {
  discovered: number;
  improved: number;
}

export interface Gap {
  area: string;
  severity: 'P0' | 'P1' | 'P2';
  potential: number;
  description?: string;
}

export interface IvyScoreCardProps {
  score: number;
  breakdown: ScoreBreakdown;
  maxScore?: number;
  agentContributions?: Record<string, AgentContribution>;
  gaps?: Gap[];
  showBreakdown?: boolean;
  showContributions?: boolean;
  showGaps?: boolean;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  onBreakdownClick?: (area: keyof ScoreBreakdown) => void;
  onGapClick?: (gap: Gap) => void;
  className?: string;
}

// ===== Configuration =====

const CATEGORY_CONFIG = {
  academic: { label: 'Academic', color: '#3b82f6', icon: '📚' },
  extracurricular: { label: 'Extracurriculars', color: '#8b5cf6', icon: '🎭' },
  leadership: { label: 'Leadership', color: '#f59e0b', icon: '👑' },
  service: { label: 'Service', color: '#22c55e', icon: '❤️' },
  passion: { label: 'Passion', color: '#ec4899', icon: '🔥' },
};

const SIZE_CONFIG = {
  sm: { circle: 150, text: 'text-3xl', label: 'text-xs' },
  md: { circle: 200, text: 'text-5xl', label: 'text-sm' },
  lg: { circle: 250, text: 'text-6xl', label: 'text-base' },
  xl: { circle: 300, text: 'text-7xl', label: 'text-lg' },
};

// ===== Circular Progress SVG =====

interface CircularProgressProps {
  value: number;
  max: number;
  size: number;
  strokeWidth?: number;
  color?: string;
}

function CircularProgress({ value, max, size, strokeWidth = 12, color = '#3b82f6' }: CircularProgressProps) {
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const percent = (value / max) * 100;
  const offset = circumference - (percent / 100) * circumference;

  return (
    <svg width={size} height={size} className="transform -rotate-90">
      {/* Background circle */}
      <circle
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        stroke="#e5e7eb"
        strokeWidth={strokeWidth}
      />

      {/* Progress circle */}
      <circle
        cx={size / 2}
        cy={size / 2}
        r={radius}
        fill="none"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeDasharray={circumference}
        strokeDashoffset={offset}
        strokeLinecap="round"
        className="transition-all duration-1000 ease-out"
      />
    </svg>
  );
}

// ===== Main Component =====

export function IvyScoreCard({
  score,
  breakdown,
  maxScore = 100,
  agentContributions,
  gaps,
  showBreakdown = true,
  showContributions = true,
  showGaps = true,
  size = 'lg',
  onBreakdownClick,
  onGapClick,
  className = '',
}: IvyScoreCardProps) {
  const [hoveredCategory, setHoveredCategory] = useState<keyof ScoreBreakdown | null>(null);

  const sizeConfig = SIZE_CONFIG[size];
  const scoreColor = score >= 90 ? '#22c55e' : score >= 75 ? '#3b82f6' : score >= 60 ? '#f59e0b' : '#ef4444';

  return (
    <div className={`bg-white dark:bg-gray-800 rounded-2xl shadow-lg p-6 ${className}`}>
      {/* Header */}
      <div className="text-center mb-6">
        <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-1">
          Your IvyScore
        </h2>
        <p className="text-sm text-gray-600 dark:text-gray-400">
          Comprehensive profile analysis
        </p>
      </div>

      {/* Main Score Circle */}
      <div className="relative flex justify-center mb-8">
        <div className="relative">
          <CircularProgress
            value={score}
            max={maxScore}
            size={sizeConfig.circle}
            strokeWidth={16}
            color={scoreColor}
          />

          {/* Score Text Overlay */}
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <div className={`font-bold ${sizeConfig.text}`} style={{ color: scoreColor }}>
              {score.toFixed(1)}
            </div>
            <div className={`text-gray-600 dark:text-gray-400 ${sizeConfig.label} font-medium`}>
              out of {maxScore}
            </div>
          </div>

          {/* Gap Indicators */}
          {showGaps && gaps && gaps.length > 0 && (
            <div className="absolute -top-2 -right-2 space-y-1">
              {gaps.slice(0, 3).map((gap, i) => (
                <button
                  key={i}
                  onClick={() => onGapClick?.(gap)}
                  className={`
                    px-2 py-1 rounded-full text-xs font-bold shadow-lg cursor-pointer
                    transition-transform hover:scale-110
                    ${gap.severity === 'P0' ? 'bg-red-500 text-white' : ''}
                    ${gap.severity === 'P1' ? 'bg-yellow-500 text-white' : ''}
                    ${gap.severity === 'P2' ? 'bg-blue-500 text-white' : ''}
                  `}
                  title={gap.description}
                >
                  +{gap.potential}
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Score Breakdown */}
      {showBreakdown && (
        <div className="space-y-3 mb-6">
          <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">
            Score Breakdown
          </h3>

          {Object.entries(breakdown).map(([category, value]) => {
            const config = CATEGORY_CONFIG[category as keyof ScoreBreakdown];
            const percent = (value / 30) * 100; // Assuming max 30 per category
            const isHovered = hoveredCategory === category;

            return (
              <button
                key={category}
                onClick={() => onBreakdownClick?.(category as keyof ScoreBreakdown)}
                onMouseEnter={() => setHoveredCategory(category as keyof ScoreBreakdown)}
                onMouseLeave={() => setHoveredCategory(null)}
                className="w-full text-left transition-transform hover:scale-[1.02]"
              >
                <div className="flex items-center justify-between mb-1">
                  <div className="flex items-center gap-2">
                    <span className="text-lg">{config.icon}</span>
                    <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
                      {config.label}
                    </span>
                  </div>
                  <span className="text-sm font-bold" style={{ color: config.color }}>
                    {value.toFixed(1)}/30
                  </span>
                </div>

                <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2 overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all duration-500"
                    style={{
                      width: `${percent}%`,
                      backgroundColor: config.color,
                      opacity: isHovered ? 1 : 0.8,
                    }}
                  />
                </div>
              </button>
            );
          })}
        </div>
      )}

      {/* Agent Contributions */}
      {showContributions && agentContributions && Object.keys(agentContributions).length > 0 && (
        <div className="border-t border-gray-200 dark:border-gray-700 pt-4">
          <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">
            Agent Contributions
          </h3>

          <div className="space-y-2">
            {Object.entries(agentContributions).map(([agentId, contribution]) => (
              <div key={agentId} className="flex items-center justify-between text-sm">
                <span className="text-gray-600 dark:text-gray-400 capitalize">
                  {agentId}
                </span>
                <div className="flex gap-3">
                  <span className="text-blue-600 dark:text-blue-400 font-medium">
                    Discovered: +{contribution.discovered}
                  </span>
                  <span className="text-green-600 dark:text-green-400 font-medium">
                    Improved: +{contribution.improved}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Gap Details */}
      {showGaps && gaps && gaps.length > 0 && (
        <div className="border-t border-gray-200 dark:border-gray-700 pt-4 mt-4">
          <h3 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-3">
            Growth Opportunities
          </h3>

          <div className="space-y-2">
            {gaps.map((gap, i) => (
              <button
                key={i}
                onClick={() => onGapClick?.(gap)}
                className={`
                  w-full text-left p-3 rounded-lg border-2 transition-all hover:shadow-md
                  ${gap.severity === 'P0' ? 'border-red-200 bg-red-50 dark:bg-red-900/10' : ''}
                  ${gap.severity === 'P1' ? 'border-yellow-200 bg-yellow-50 dark:bg-yellow-900/10' : ''}
                  ${gap.severity === 'P2' ? 'border-blue-200 bg-blue-50 dark:bg-blue-900/10' : ''}
                `}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium text-gray-900 dark:text-white">
                    {gap.area}
                  </span>
                  <span className={`
                    px-2 py-0.5 rounded-full text-xs font-bold
                    ${gap.severity === 'P0' ? 'bg-red-500 text-white' : ''}
                    ${gap.severity === 'P1' ? 'bg-yellow-500 text-white' : ''}
                    ${gap.severity === 'P2' ? 'bg-blue-500 text-white' : ''}
                  `}>
                    +{gap.potential} potential
                  </span>
                </div>
                {gap.description && (
                  <p className="text-xs text-gray-600 dark:text-gray-400">
                    {gap.description}
                  </p>
                )}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ===== Compact Version =====

export function IvyScoreCompact({ score, maxScore = 100 }: { score: number; maxScore?: number }) {
  const scoreColor = score >= 90 ? '#22c55e' : score >= 75 ? '#3b82f6' : score >= 60 ? '#f59e0b' : '#ef4444';

  return (
    <div className="inline-flex items-center gap-3 bg-white dark:bg-gray-800 rounded-lg px-4 py-2 shadow">
      <div className="relative w-12 h-12">
        <CircularProgress
          value={score}
          max={maxScore}
          size={48}
          strokeWidth={6}
          color={scoreColor}
        />
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-sm font-bold" style={{ color: scoreColor }}>
            {score.toFixed(0)}
          </span>
        </div>
      </div>
      <div>
        <div className="text-sm font-semibold text-gray-900 dark:text-white">
          IvyScore
        </div>
        <div className="text-xs text-gray-600 dark:text-gray-400">
          out of {maxScore}
        </div>
      </div>
    </div>
  );
}
