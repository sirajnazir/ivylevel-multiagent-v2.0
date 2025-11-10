/**
 * Handoff Dialog Component
 *
 * Displays agent handoff UI with:
 * - Full modal dialog
 * - Compact banner variant
 * - Context display
 * - Accept/decline actions
 * - Keyboard shortcuts
 *
 * File: frontend/components/multi-agent/HandoffDialog.tsx
 * Version: 1.0
 * Date: January 9, 2025
 */

'use client';

import React, { useEffect } from 'react';
import { AgentAvatar, getAgentConfig, type AgentId } from '../core/AgentAvatar';

// ===== Types =====

export interface HandoffContext {
  summary: string;
  key_findings?: string[];
  recommendations?: string[];
  data?: Record<string, any>;
}

export interface HandoffDialogProps {
  fromAgent: AgentId;
  toAgent: AgentId;
  reason: string;
  context: HandoffContext;
  onAccept: () => void;
  onDecline: () => void;
  variant?: 'modal' | 'banner';
  className?: string;
}

// ===== Banner Variant (Compact) =====

function HandoffBanner({
  fromAgent,
  toAgent,
  reason,
  onAccept,
  onDecline,
  className = '',
}: Omit<HandoffDialogProps, 'context' | 'variant'>) {
  const fromConfig = getAgentConfig(fromAgent);
  const toConfig = getAgentConfig(toAgent);

  return (
    <div
      className={`
        bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-900/20 dark:to-purple-900/20
        border-l-4 border-blue-500 p-4 rounded-lg shadow-sm
        ${className}
      `}
    >
      <div className="flex items-center justify-between gap-4">
        {/* Handoff Info */}
        <div className="flex items-center gap-3 flex-1">
          <AgentAvatar agentId={fromAgent} size="sm" />
          <svg
            className="w-5 h-5 text-blue-500"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M13 7l5 5m0 0l-5 5m5-5H6"
            />
          </svg>
          <AgentAvatar agentId={toAgent} size="sm" />

          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-gray-900 dark:text-white">
              {fromConfig.name} → {toConfig.name}
            </p>
            <p className="text-xs text-gray-600 dark:text-gray-400 truncate">
              {reason}
            </p>
          </div>
        </div>

        {/* Actions */}
        <div className="flex gap-2">
          <button
            onClick={onDecline}
            className="px-3 py-1.5 text-sm font-medium text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
          >
            Decline
          </button>
          <button
            onClick={onAccept}
            className="px-3 py-1.5 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 transition-colors"
          >
            Accept
          </button>
        </div>
      </div>
    </div>
  );
}

// ===== Modal Variant (Full) =====

export function HandoffDialog({
  fromAgent,
  toAgent,
  reason,
  context,
  onAccept,
  onDecline,
  variant = 'modal',
  className = '',
}: HandoffDialogProps) {
  const fromConfig = getAgentConfig(fromAgent);
  const toConfig = getAgentConfig(toAgent);

  // Handle keyboard shortcuts
  useEffect(() => {
    if (variant !== 'modal') return;

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
        onAccept();
      } else if (e.key === 'Escape') {
        onDecline();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [variant, onAccept, onDecline]);

  // Render banner variant
  if (variant === 'banner') {
    return (
      <HandoffBanner
        fromAgent={fromAgent}
        toAgent={toAgent}
        reason={reason}
        onAccept={onAccept}
        onDecline={onDecline}
        className={className}
      />
    );
  }

  // Render modal variant
  return (
    <div className={`fixed inset-0 z-50 flex items-center justify-center p-4 ${className}`}>
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/50 backdrop-blur-sm"
        onClick={onDecline}
      />

      {/* Dialog */}
      <div className="relative bg-white dark:bg-gray-900 rounded-xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-500 to-purple-500 px-6 py-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold text-white">
              Agent Handoff
            </h2>
            <button
              onClick={onDecline}
              className="p-1 rounded-lg hover:bg-white/20 transition-colors"
            >
              <svg
                className="w-6 h-6 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M6 18L18 6M6 6l12 12"
                />
              </svg>
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-200px)]">
          {/* Agent Transfer */}
          <div className="flex items-center justify-center gap-4 mb-6">
            <div className="text-center">
              <AgentAvatar agentId={fromAgent} size="lg" showName />
              <p className="text-xs text-gray-600 dark:text-gray-400 mt-2">
                Current Agent
              </p>
            </div>

            <svg
              className="w-12 h-12 text-blue-500"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M13 7l5 5m0 0l-5 5m5-5H6"
              />
            </svg>

            <div className="text-center">
              <AgentAvatar agentId={toAgent} size="lg" showName />
              <p className="text-xs text-gray-600 dark:text-gray-400 mt-2">
                Next Agent
              </p>
            </div>
          </div>

          {/* Reason */}
          <div className="mb-6">
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-2">
              Why this handoff?
            </h3>
            <p className="text-sm text-gray-700 dark:text-gray-300">
              {reason}
            </p>
          </div>

          {/* Context Summary */}
          <div className="mb-6">
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-2">
              Summary
            </h3>
            <p className="text-sm text-gray-700 dark:text-gray-300">
              {context.summary}
            </p>
          </div>

          {/* Key Findings */}
          {context.key_findings && context.key_findings.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-2">
                Key Findings
              </h3>
              <ul className="space-y-2">
                {context.key_findings.map((finding, index) => (
                  <li
                    key={index}
                    className="flex items-start gap-2 text-sm text-gray-700 dark:text-gray-300"
                  >
                    <svg
                      className="w-5 h-5 text-blue-500 flex-shrink-0 mt-0.5"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path
                        fillRule="evenodd"
                        d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                        clipRule="evenodd"
                      />
                    </svg>
                    <span>{finding}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Recommendations */}
          {context.recommendations && context.recommendations.length > 0 && (
            <div className="mb-6">
              <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-2">
                Recommendations for Next Agent
              </h3>
              <ul className="space-y-2">
                {context.recommendations.map((rec, index) => (
                  <li
                    key={index}
                    className="flex items-start gap-2 text-sm text-gray-700 dark:text-gray-300"
                  >
                    <svg
                      className="w-5 h-5 text-purple-500 flex-shrink-0 mt-0.5"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path d="M10 2a6 6 0 00-6 6v3.586l-.707.707A1 1 0 004 14h12a1 1 0 00.707-1.707L16 11.586V8a6 6 0 00-6-6zM10 18a3 3 0 01-3-3h6a3 3 0 01-3 3z" />
                    </svg>
                    <span>{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="bg-gray-50 dark:bg-gray-800 px-6 py-4 flex items-center justify-between border-t border-gray-200 dark:border-gray-700">
          <div className="text-xs text-gray-600 dark:text-gray-400">
            Press <kbd className="px-2 py-1 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded">Esc</kbd> to decline,{' '}
            <kbd className="px-2 py-1 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded">⌘ Enter</kbd> to accept
          </div>

          <div className="flex gap-3">
            <button
              onClick={onDecline}
              className="px-4 py-2 text-sm font-medium text-gray-700 dark:text-gray-300 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
            >
              Decline
            </button>
            <button
              onClick={onAccept}
              className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 transition-colors shadow-lg shadow-blue-500/50"
            >
              Accept Handoff
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
